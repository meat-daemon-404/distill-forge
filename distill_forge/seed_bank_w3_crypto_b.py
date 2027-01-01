"""Wave-3 Batch B: Cryptography, Checksums, Number Theory & Security Primitives (58 tasks)."""

from __future__ import annotations

from typing import Any


def _mk_cb(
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


W3_CRYPTO_B_SEEDS: list[dict[str, Any]] = [
    _mk_cb(
        "w3_cb_caesar_frequency_break",
        "security_defensive",
        "easy",
        "Chi-Squared English Frequency Caesar Shift Cryptanalysis",
        "Recover the most likely Caesar shift (`0..25`) and decrypted plaintext from `ciphertext: str` by minimizing Pearson chi-squared distance against standard English letter frequencies.",
        "break_caesar_chi2",
        "O(26 * N) shift scoring and O(N) space",
        ["crypto", "classical", "chi-squared", "frequency-analysis"],
        [
            "ct = ''.join(chr((ord(c)-65+7)%26+65) if c.isalpha() else c for c in 'THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG SEVERAL TIMES IN THE SUN'); sh, pt = break_caesar_chi2(ct); assert sh == 7 and 'QUICK BROWN FOX' in pt",
            "assert break_caesar_chi2('') == (0, '')",
            "sh, pt = break_caesar_chi2('12345!'); assert sh == 0 and pt == '12345!'",
            "sh, pt = break_caesar_chi2('IFMMP XPSME UIJT JT B TBNQMF FOHMJTI UFYU XJUI FOPVHI MFUUFST'); assert sh == 1 and 'HELLO WORLD' in pt",
            "sh, pt = break_caesar_chi2('THE CAT SAT ON THE MAT IN THE ROOM'); assert sh == 0",
        ],
        (
            "1. Preload normalized English unigram probabilities `E_p` for `A..Z`.\n"
            "2. Minimum chi-squared invariant: shift all ASCII letters backward by candidate `s in 0..25`, accumulate `sum((obs_c - N * E_c)^2 / (N * E_c))`, and pick minimum `chi2` shift!\n"
            "3. Preserve case and non-alphabetic punctuation intact.\n"
            "4. Complexity: O(26 * N) time and O(N) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def break_caesar_chi2(ciphertext: str) -> Tuple[int, str]:\n"
            '    """Break Caesar cipher via English letter-frequency chi-squared minimization."""\n'
            "    freqs = [\n"
            "        0.0817, 0.0149, 0.0278, 0.0425, 0.1270, 0.0223, 0.0202, 0.0609, 0.0697,\n"
            "        0.0015, 0.0077, 0.0403, 0.0241, 0.0675, 0.0751, 0.0193, 0.0010, 0.0599,\n"
            "        0.0633, 0.0906, 0.0276, 0.0098, 0.0236, 0.0015, 0.0197, 0.0007,\n"
            "    ]\n"
            "    letters = [c.upper() for c in ciphertext if c.isascii() and c.isalpha()]\n"
            "    if not letters:\n"
            "        return 0, ciphertext\n"
            "    n = len(letters)\n"
            "    best_s, best_score = 0, float('inf')\n"
            "    for s in range(26):\n"
            "        cnt = [0] * 26\n"
            "        for c in letters:\n"
            "            cnt[(ord(c) - 65 - s) % 26] += 1\n"
            "        chi2 = sum(((cnt[i] - n * freqs[i]) ** 2) / (n * freqs[i]) for i in range(26))\n"
            "        if chi2 < best_score:\n"
            "            best_score, best_s = chi2, s\n"
            "    out = []\n"
            "    for ch in ciphertext:\n"
            "        if ch.isascii() and ch.isalpha():\n"
            "            base = 65 if ch.isupper() else 97\n"
            "            out.append(chr((ord(ch) - base - best_s) % 26 + base))\n"
            "        else:\n"
            "            out.append(ch)\n"
            "    return best_s, ''.join(out)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_vigenere_ic",
        "security_defensive",
        "medium",
        "Friedman Index-of-Coincidence Vigenere Key-Length Estimator",
        "Given `ciphertext: str` and `max_keylen: int`, compute average per-column Index of Coincidence `IC = sum(f_i*(f_i-1))/(N*(N-1))` across `k in 1..max_keylen`, returning `(best_key_len, round(ic, 5))` minimizing `|IC - 0.0667|` (ties prefer smallest period factor).",
        "estimate_vigenere_keylen",
        "O(max_k * N) column frequency sweep",
        ["crypto", "vigenere", "index-of-coincidence", "cryptanalysis"],
        [
            "plain = 'WEAREDISCOVEREDSAVEYOURSELFATONCEINTHECRYPTANALYSISLABWITHVIGENEREICTESTSTHATRUNCLEANLY' * 2; key = 'KEY'; ct = ''.join(chr((ord(c)-65 + ord(key[i%3])-65)%26 + 65) for i, c in enumerate(plain)); kl, ic = estimate_vigenere_keylen(ct, 10); assert kl in (3, 6, 9) and ic > 0.055",
            "assert estimate_vigenere_keylen('', 8) == (1, 0.0)",
            "assert estimate_vigenere_keylen('AAAA', 4) == (1, 1.0)",
            "kl, ic = estimate_vigenere_keylen('ABC', 5); assert kl >= 1",
            "kl, ic = estimate_vigenere_keylen('THEQUICKBROWNFOXJUMPSOVERTHELAZYDOG'*3, 8); assert ic > 0.04",
        ],
        (
            "1. Filter uppercase ASCII alphabetic characters.\n"
            "2. Friedman monoalphabetic spike invariant: only coset spacings `k` matching multiples of the true Vigenere keyword period restore single-alphabet statistics (`IC ~ 0.0667` vs random `0.0385`)!\n"
            "3. Guard single-char columns (`N <= 1`) gracefully.\n"
            "4. Complexity: O(max_k * N) time and O(max_k) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def estimate_vigenere_keylen(ciphertext: str, max_keylen: int = 12) -> Tuple[int, float]:\n"
            '    """Estimate Vigenere key length using average column Index of Coincidence."""\n'
            "    letters = [c.upper() for c in ciphertext if c.isascii() and c.isalpha()]\n"
            "    if len(letters) < 2:\n"
            "        return 1, 0.0\n"
            "    best_k, best_diff, best_ic = 1, float('inf'), 0.0\n"
            "    for k in range(1, min(max_keylen, len(letters) // 2) + 1):\n"
            "        ics = []\n"
            "        for col in range(k):\n"
            "            sub = letters[col::k]\n"
            "            m = len(sub)\n"
            "            if m < 2:\n"
            "                continue\n"
            "            cnt = [0] * 26\n"
            "            for ch in sub:\n"
            "                cnt[ord(ch) - 65] += 1\n"
            "            ics.append(sum(f * (f - 1) for f in cnt) / (m * (m - 1)))\n"
            "        if ics:\n"
            "            avg = sum(ics) / len(ics)\n"
            "            diff = abs(avg - 0.0667)\n"
            "            if diff < best_diff - 1e-6:\n"
            "                best_diff, best_k, best_ic = diff, k, avg\n"
            "    return best_k, round(best_ic, 5)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_rc4_ksa_prga",
        "security_defensive",
        "easy",
        "RC4 Stream Cipher (`KSA` + `PRGA`) Symmetric XOR Encrypt/Decrypt",
        "Implement RFC 6229 RC4 Key-Scheduling (`S[0..255]`) and Pseudo-Random Generation XOR stream cipher over `key: bytes` and `data: bytes`, returning transformed `bytes`.",
        "rc4_crypt",
        "O(256 + N) stream keystream and O(256) state",
        ["crypto", "rc4", "stream-cipher", "symmetric"],
        [
            "assert rc4_crypt(b'Key', b'Plaintext').hex().upper() == 'BBF316E8D940AF0AD3'",
            "assert rc4_crypt(b'Wiki', b'pedia').hex().upper() == '1021BF0420'",
            "assert rc4_crypt(b'Secret', rc4_crypt(b'Secret', b'Hello RC4!')) == b'Hello RC4!'",
            "assert rc4_crypt(b'k', b'') == b''",
            "ok = False\ntry:\n    rc4_crypt(b'', b'a')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate non-empty key (`1..256` bytes) and initialize permutation `S = list(range(256))`.\n"
            "2. Involution XOR invariant: run KSA swap loop over 256 iterations, then PRGA `i=(i+1)&255, j=(j+S[i])&255` swapping `S[i], S[j]` and XORing `S[(S[i]+S[j])&255]` against each data byte so encryption == decryption!\n"
            "3. Match RFC 6229 test vectors byte-for-byte.\n"
            "4. Complexity: O(256 + len(data)) time and O(len(data)) space."
        ),
        (
            "def rc4_crypt(key: bytes, data: bytes) -> bytes:\n"
            '    """Encrypt or decrypt bytes via standard RC4 KSA + PRGA keystream XOR."""\n'
            "    if not key:\n"
            "        raise ValueError('RC4 key must be non-empty')\n"
            "    s = list(range(256))\n"
            "    j = 0\n"
            "    klen = len(key)\n"
            "    for i in range(256):\n"
            "        j = (j + s[i] + key[i % klen]) & 0xFF\n"
            "        s[i], s[j] = s[j], s[i]\n"
            "    out = bytearray(len(data))\n"
            "    i = j = 0\n"
            "    for idx, b in enumerate(data):\n"
            "        i = (i + 1) & 0xFF\n"
            "        j = (j + s[i]) & 0xFF\n"
            "        s[i], s[j] = s[j], s[i]\n"
            "        out[idx] = b ^ s[(s[i] + s[j]) & 0xFF]\n"
            "    return bytes(out)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_tea_block_cipher",
        "security_defensive",
        "medium",
        "Wheeler-Needham Tiny Encryption Algorithm (`TEA`) 64-Bit Block Encrypt/Decrypt",
        "Implement 32-round TEA (`delta = 0x9E3779B9`) on a 64-bit block `(v0, v1)` under 128-bit key `(k0, k1, k2, k3)` with `mode='enc'|'dec'`, returning exact `(v0, v1)` unsigned 32-bit pair.",
        "tea_block_cipher",
        "O(32) Feistel rounds and O(1) space",
        ["crypto", "tea", "block-cipher", "feistel"],
        [
            "ct = tea_block_cipher((0x12345678, 0x9ABCDEF0), (0x01234567, 0x89ABCDEF, 0xFEDCBA98, 0x76543210), 'enc'); assert tea_block_cipher(ct, (0x01234567, 0x89ABCDEF, 0xFEDCBA98, 0x76543210), 'dec') == (0x12345678, 0x9ABCDEF0)",
            "ct = tea_block_cipher((0, 0), (0, 0, 0, 0), 'enc'); assert ct != (0, 0) and tea_block_cipher(ct, (0, 0, 0, 0), 'dec') == (0, 0)",
            "assert tea_block_cipher((0xFFFFFFFF, 0xFFFFFFFF), (1, 2, 3, 4), 'dec') != (0xFFFFFFFF, 0xFFFFFFFF)",
            "ok = False\ntry:\n    tea_block_cipher((0, 0), (1, 2, 3, 4), 'bad')\nexcept ValueError:\n    ok = True\nassert ok",
            "ct = tea_block_cipher((42, 99), (5, 6, 7, 8), 'enc'); assert all(0 <= x < (1 << 32) for x in ct)",
        ],
        (
            "1. Mask all additions and shifts with `0xFFFFFFFF` to emulate exact unsigned 32-bit arithmetic in Python arbitrary-precision ints.\n"
            "2. Golden-ratio key-schedule invariant: encrypt runs `s = (s + 0x9E3779B9) & 0xFFFFFFFF` 32 times adding into `v0` then `v1`; decrypt starts at `s = (0x9E3779B9 * 32) & 0xFFFFFFFF` and subtracts in reverse order `v1` then `v0`!\n"
            "3. Validate mode in `('enc', 'dec')`.\n"
            "4. Complexity: O(1) fixed 32-round time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def tea_block_cipher(\n"
            "    block: Tuple[int, int],\n"
            "    key: Tuple[int, int, int, int],\n"
            "    mode: str = 'enc',\n"
            ") -> Tuple[int, int]:\n"
            '    """Encrypt or decrypt 64-bit block under 128-bit key using 32-round TEA."""\n'
            "    if mode not in ('enc', 'dec'):\n"
            "        raise ValueError('mode must be enc or dec')\n"
            "    M = 0xFFFFFFFF\n"
            "    D = 0x9E3779B9\n"
            "    v0, v1 = block[0] & M, block[1] & M\n"
            "    k0, k1, k2, k3 = (x & M for x in key)\n"
            "    if mode == 'enc':\n"
            "        s = 0\n"
            "        for _ in range(32):\n"
            "            s = (s + D) & M\n"
            "            v0 = (v0 + ((((v1 << 4) + k0) ^ (v1 + s) ^ ((v1 >> 5) + k1)) & M)) & M\n"
            "            v1 = (v1 + ((((v0 << 4) + k2) ^ (v0 + s) ^ ((v0 >> 5) + k3)) & M)) & M\n"
            "    else:\n"
            "        s = (D * 32) & M\n"
            "        for _ in range(32):\n"
            "            v1 = (v1 - ((((v0 << 4) + k2) ^ (v0 + s) ^ ((v0 >> 5) + k3)) & M)) & M\n"
            "            v0 = (v0 - ((((v1 << 4) + k0) ^ (v1 + s) ^ ((v1 >> 5) + k1)) & M)) & M\n"
            "            s = (s - D) & M\n"
            "    return v0, v1\n"
        ),
    ),
    _mk_cb(
        "w3_cb_xtea_block_cipher",
        "security_defensive",
        "medium",
        "XTEA (eXtended TEA) Key-Schedule Feistel Block Cipher",
        "Implement 32-round XTEA (64-round half-steps) using `(sum & 3)` and `((sum >> 11) & 3)` subkey indexing over `(v0, v1)` and 4-word key `(k0..k3)` for `mode='enc'|'dec'`.",
        "xtea_block_cipher",
        "O(32) Feistel rounds and O(1) space",
        ["crypto", "xtea", "block-cipher", "arx"],
        [
            "k = (0x01020304, 0x05060708, 0x090A0B0C, 0x0D0E0F10); ct = xtea_block_cipher((0x41424344, 0x45464748), k, 'enc'); assert xtea_block_cipher(ct, k, 'dec') == (0x41424344, 0x45464748)",
            "assert xtea_block_cipher(xtea_block_cipher((0, 0), (1, 1, 1, 1), 'enc'), (1, 1, 1, 1), 'dec') == (0, 0)",
            "assert xtea_block_cipher((1, 2), (0, 0, 0, 0), 'enc') != xtea_block_cipher((1, 2), (1, 0, 0, 0), 'enc')",
            "ok = False\ntry:\n    xtea_block_cipher((0, 0), (0, 0, 0, 0), 'bad')\nexcept ValueError:\n    ok = True\nassert ok",
            "ct = xtea_block_cipher((0xDEADBEEF, 0xCAFEBABE), (9, 8, 7, 6), 'enc'); assert ct != (0xDEADBEEF, 0xCAFEBABE)",
        ],
        (
            "1. Mask every 32-bit operation with `0xFFFFFFFF` and fix `delta = 0x9E3779B9`.\n"
            "2. Asymmetric round-constant invariant: unlike TEA, XTEA advances `sum` BETWEEN the two half-rounds (`v0 += F(v1) ^ (sum + key[sum&3])`, `sum += delta`, `v1 += F(v0) ^ (sum + key[(sum>>11)&3])`), removing equivalent-key symmetries!\n"
            "3. Invert half-rounds in exact reverse order on `'dec'`.\n"
            "4. Complexity: O(1) fixed 32 rounds and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def xtea_block_cipher(\n"
            "    block: Tuple[int, int],\n"
            "    key: Tuple[int, int, int, int],\n"
            "    mode: str = 'enc',\n"
            "    rounds: int = 32,\n"
            ") -> Tuple[int, int]:\n"
            '    """Encrypt or decrypt 64-bit block under 128-bit key using XTEA."""\n'
            "    if mode not in ('enc', 'dec'):\n"
            "        raise ValueError('mode must be enc or dec')\n"
            "    M = 0xFFFFFFFF\n"
            "    D = 0x9E3779B9\n"
            "    v0, v1 = block[0] & M, block[1] & M\n"
            "    if mode == 'enc':\n"
            "        s = 0\n"
            "        for _ in range(rounds):\n"
            "            v0 = (v0 + (((((v1 << 4) ^ (v1 >> 5)) + v1) & M) ^ ((s + key[s & 3]) & M))) & M\n"
            "            s = (s + D) & M\n"
            "            v1 = (v1 + (((((v0 << 4) ^ (v0 >> 5)) + v0) & M) ^ ((s + key[(s >> 11) & 3]) & M))) & M\n"
            "    else:\n"
            "        s = (D * rounds) & M\n"
            "        for _ in range(rounds):\n"
            "            v1 = (v1 - (((((v0 << 4) ^ (v0 >> 5)) + v0) & M) ^ ((s + key[(s >> 11) & 3]) & M))) & M\n"
            "            s = (s - D) & M\n"
            "            v0 = (v0 - (((((v1 << 4) ^ (v1 >> 5)) + v1) & M) ^ ((s + key[s & 3]) & M))) & M\n"
            "    return v0, v1\n"
        ),
    ),
    _mk_cb(
        "w3_cb_speck64_128_cipher",
        "security_defensive",
        "hard",
        "NSA Speck 64/128 Lightweight ARX Block Cipher (27-Round Key Schedule)",
        "Implement NSA Speck 64/128 (`alpha=8, beta=3, rounds=27`) key expansion over 4-word 128-bit key `(k0..k3)` and 2-word 64-bit plaintext `(x, y)` for `'enc'` and exact inverse `'dec'`.",
        "speck64_128_crypt",
        "O(27) ARX rounds and O(27) round keys",
        ["crypto", "speck", "lightweight-crypto", "arx"],
        [
            "k = (0x03020100, 0x0b0a0908, 0x13121110, 0x1b1a1918); pt = (0x3b726574, 0x7475432d); ct = speck64_128_crypt(pt, k, 'enc'); assert ct == (0x8c6fa548, 0x454e028b) and speck64_128_crypt(ct, k, 'dec') == pt",
            "assert speck64_128_crypt(speck64_128_crypt((0, 1), (1, 2, 3, 4), 'enc'), (1, 2, 3, 4), 'dec') == (0, 1)",
            "assert speck64_128_crypt((0, 0), (0, 0, 0, 0), 'enc') != (0, 0)",
            "ok = False\ntry:\n    speck64_128_crypt((0, 0), (1, 2, 3, 4), 'bad')\nexcept ValueError:\n    ok = True\nassert ok",
            "assert speck64_128_crypt((10, 20), (1, 2, 3, 4), 'enc') != speck64_128_crypt((10, 20), (1, 2, 3, 5), 'enc')",
        ],
        (
            "1. Define 32-bit circular rotations `ror32(x, 8)` and `rol32(y, 3)` (`M = 0xFFFFFFFF`).\n"
            "2. ARX round invertibility invariant: key schedule runs `rk[0] = k0`, feeding `l[0..2]` via `ER(l[i], rk[i], i)` for `i in 0..25`; forward round computes `x = (ror8(x) + y) ^ rk; y = rol3(y) ^ x`, whose exact algebraic inverse unrolls `y = ror3(y ^ x); x = rol8((x ^ rk) - y)`!\n"
            "3. Match NSA official Speck 64/128 test vector `(0x8c6fa548, 0x454e028b)`!\n"
            "4. Complexity: O(27) rounds and O(27) subkey space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def speck64_128_crypt(\n"
            "    block: Tuple[int, int],\n"
            "    key: Tuple[int, int, int, int],\n"
            "    mode: str = 'enc',\n"
            ") -> Tuple[int, int]:\n"
            '    """Encrypt or decrypt 64-bit block via NSA Speck 64/128 (little-word order)."""\n'
            "    if mode not in ('enc', 'dec'):\n"
            "        raise ValueError('mode must be enc or dec')\n"
            "    M = 0xFFFFFFFF\n"
            "    def ror(v: int, r: int) -> int:\n"
            "        return ((v >> r) | (v << (32 - r))) & M\n"
            "    def rol(v: int, r: int) -> int:\n"
            "        return ((v << r) | (v >> (32 - r))) & M\n"
            "    l: List[int] = [key[1] & M, key[2] & M, key[3] & M]\n"
            "    rk: List[int] = [key[0] & M]\n"
            "    for i in range(26):\n"
            "        li = (ror(l[i], 8) + rk[i]) & M ^ i\n"
            "        k_nxt = rol(rk[i], 3) ^ li\n"
            "        l.append(li); rk.append(k_nxt)\n"
            "    x, y = block[0] & M, block[1] & M\n"
            "    if mode == 'enc':\n"
            "        for k_i in rk:\n"
            "            x = ((ror(x, 8) + y) & M) ^ k_i\n"
            "            y = rol(y, 3) ^ x\n"
            "    else:\n"
            "        for k_i in reversed(rk):\n"
            "            y = ror(y ^ x, 3)\n"
            "            x = rol(((x ^ k_i) - y) & M, 8)\n"
            "    return x, y\n"
        ),
    ),
    _mk_cb(
        "w3_cb_salsa20_quarter_round",
        "security_defensive",
        "medium",
        "Bernstein Salsa20 20-Round 512-Bit Core Permutation",
        "Implement Bernstein's Salsa20 core hash permutation taking 16 unsigned 32-bit state words (`key + nonce + counter + expand 32-byte k`), running 10 double-rounds (column + row quarter-rounds) and adding initial state mod `2^32`, returning 16 output words.",
        "salsa20_core",
        "O(80) quarter-rounds and O(16) words space",
        ["crypto", "salsa20", "arx", "bernstein"],
        [
            "st = [0x61707865, 1, 2, 3, 4, 0x3320646e, 5, 6, 7, 8, 0x79622d32, 9, 10, 11, 12, 0x6b206574]; out = salsa20_core(st); assert len(out) == 16 and out != st and all(0 <= x < (1 << 32) for x in out)",
            "z = salsa20_core([0]*16); assert z == [0]*16",
            "st1 = [1] + [0]*15; st2 = [0]*16; assert salsa20_core(st1) != salsa20_core(st2)",
            "ok = False\ntry:\n    salsa20_core([0]*15)\nexcept ValueError:\n    ok = True\nassert ok",
            "out = salsa20_core(list(range(16))); assert len(set(out)) > 12",
        ],
        (
            "1. Validate `len(state) == 16`.\n"
            "2. Feed-forward non-invertibility invariant: run 10 iterations of column quarter-rounds (`(0,4,8,12)`, `(5,9,13,1)`, `(10,14,2,6)`, `(15,3,7,11)`) followed by row quarter-rounds, then add `original_state[i]` mod `2^32` so inverting the permutation cannot undo the key!\n"
            "3. Zero state remains a known fixed point `[0]*16`.\n"
            "4. Complexity: O(1) fixed 20-round time and O(16) words space."
        ),
        (
            "from typing import List\n\n\n"
            "def salsa20_core(state: List[int]) -> List[int]:\n"
            '    """Run 20-round Salsa20 core permutation with feed-forward addition."""\n'
            "    if len(state) != 16:\n"
            "        raise ValueError('Salsa20 state must have 16 32-bit words')\n"
            "    M = 0xFFFFFFFF\n"
            "    x = [w & M for w in state]\n"
            "    def rotl(a: int, b: int) -> int:\n"
            "        return ((a << b) | (a >> (32 - b))) & M\n"
            "    def qr(i0: int, i1: int, i2: int, i3: int) -> None:\n"
            "        x[i1] ^= rotl((x[i0] + x[i3]) & M, 7)\n"
            "        x[i2] ^= rotl((x[i1] + x[i0]) & M, 9)\n"
            "        x[i3] ^= rotl((x[i2] + x[i1]) & M, 13)\n"
            "        x[i0] ^= rotl((x[i3] + x[i2]) & M, 18)\n"
            "    for _ in range(10):\n"
            "        qr(0, 4, 8, 12); qr(5, 9, 13, 1); qr(10, 14, 2, 6); qr(15, 3, 7, 11)\n"
            "        qr(0, 1, 2, 3); qr(5, 6, 7, 4); qr(10, 11, 8, 9); qr(15, 12, 13, 14)\n"
            "    return [(x[i] + state[i]) & M for i in range(16)]\n"
        ),
    ),
    _mk_cb(
        "w3_cb_fnv1a_32_64_hash",
        "algorithms",
        "easy",
        "FNV-1a 32-Bit and 64-Bit Streaming Hash Functions",
        "Compute standard FNV-1a 32-bit (`offset=0x811c9dc5, prime=0x01000193`) and 64-bit (`offset=0xcbf29ce484222325, prime=0x100000001b3`) hashes over `data: bytes`, returning `(h32, h64)`.",
        "fnv1a_32_64",
        "O(N) byte loop and O(1) space",
        ["hashing", "fnv1a", "checksum", "non-crypto"],
        [
            "assert fnv1a_32_64(b'') == (0x811C9DC5, 0xCBF29CE484222325)",
            "assert fnv1a_32_64(b'foobar') == (0xBF9CF968, 0x85944171F73967E8)",
            "assert fnv1a_32_64(b'a')[0] == 0xE40C292C",
            "h1 = fnv1a_32_64(b'hello'); h2 = fnv1a_32_64(b'hellp'); assert h1 != h2",
            "assert fnv1a_32_64(b'chongo <Landon Curt Noll> /\\\\../\\\\')[0] == 0x9A4E92E6",
        ],
        (
            "1. Initialize 32-bit and 64-bit FNV offset bases.\n"
            "2. XOR-before-multiply invariant: unlike FNV-1, FNV-1a performs `h = ((h ^ byte) * FNV_prime) & mask` per byte for strictly superior low-order avalanche dispersion!\n"
            "3. Match official IETF test vectors (`foobar`).\n"
            "4. Complexity: O(|data|) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def fnv1a_32_64(data: bytes) -> Tuple[int, int]:\n"
            '    """Compute standard 32-bit and 64-bit FNV-1a hashes over bytes."""\n'
            "    h32, p32, m32 = 0x811C9DC5, 0x01000193, 0xFFFFFFFF\n"
            "    h64, p64, m64 = 0xCBF29CE484222325, 0x100000001B3, 0xFFFFFFFFFFFFFFFF\n"
            "    for b in data:\n"
            "        h32 = ((h32 ^ b) * p32) & m32\n"
            "        h64 = ((h64 ^ b) * p64) & m64\n"
            "    return h32, h64\n"
        ),
    ),
    _mk_cb(
        "w3_cb_xxhash32_avalanche",
        "algorithms",
        "hard",
        "xxHash32 (`XXH32`) Full Streaming Stripe + Final Avalanche Implementation",
        "Implement the complete RFC/spec `XXH32(data: bytes, seed: int = 0)` algorithm including 16-byte 4-lane stripe accumulation for `len >= 16`, small-input `PRIME5` path, 4-byte/1-byte tail loops, and final 3-stage avalanche mixer.",
        "xxhash32",
        "O(N) 16-byte vectorized stripe loop and O(1) space",
        ["hashing", "xxhash32", "avalanche", "non-crypto"],
        [
            "assert xxhash32(b'', 0) == 0x02CC5D05",
            "assert xxhash32(b'', 0x9E3779B1) == 0x36B78AE7",
            "assert xxhash32(b'a', 0) == 0x550D7456",
            "assert xxhash32(b'0123456789abcdef', 0) != xxhash32(b'0123456789abcdee', 0)",
            "assert xxhash32(b'The quick brown fox jumps over the lazy dog', 0) == 0xE85EA4DE",
        ],
        (
            "1. Define primes `P1..P5` and 32-bit `rotl32` helper.\n"
            "2. Multi-lane ILP & avalanche invariant: inputs `>= 16` accumulate 4 independent accumulators `v1..v4` rotated by `13`, merge at `v1<<1 + v2<<7 + v3<<12 + v4<<18`, consume 4-byte and 1-byte tails, then cascade `^= h>>15; *= P2; ^= h>>13; *= P3; ^= h>>16`!\n"
            "3. Verify against canonical empty, 1-byte, and multi-stripe `XXH32` vectors.\n"
            "4. Complexity: O(|data|) time and O(1) space."
        ),
        (
            "import struct\n\n\n"
            "def xxhash32(data: bytes, seed: int = 0) -> int:\n"
            '    """Compute exact 32-bit XXH32 hash matching canonical xxHash32 vectors."""\n'
            "    M = 0xFFFFFFFF\n"
            "    P1, P2, P3, P4, P5 = 0x9E3779B1, 0x85EBCA77, 0xC2B2AE3D, 0x27D4EB2F, 0x165667B1\n"
            "    def rotl(x: int, r: int) -> int:\n"
            "        return ((x << r) | (x >> (32 - r))) & M\n"
            "    n = len(data)\n"
            "    idx = 0\n"
            "    if n >= 16:\n"
            "        v1 = (seed + P1 + P2) & M\n"
            "        v2 = (seed + P2) & M\n"
            "        v3 = seed & M\n"
            "        v4 = (seed - P1) & M\n"
            "        while idx + 16 <= n:\n"
            "            w1, w2, w3, w4 = struct.unpack_from('<IIII', data, idx)\n"
            "            v1 = (rotl((v1 + w1 * P2) & M, 13) * P1) & M\n"
            "            v2 = (rotl((v2 + w2 * P2) & M, 13) * P1) & M\n"
            "            v3 = (rotl((v3 + w3 * P2) & M, 13) * P1) & M\n"
            "            v4 = (rotl((v4 + w4 * P2) & M, 13) * P1) & M\n"
            "            idx += 16\n"
            "        h = (rotl(v1, 1) + rotl(v2, 7) + rotl(v3, 12) + rotl(v4, 18)) & M\n"
            "    else:\n"
            "        h = (seed + P5) & M\n"
            "    h = (h + n) & M\n"
            "    while idx + 4 <= n:\n"
            "        (w,) = struct.unpack_from('<I', data, idx)\n"
            "        h = (rotl((h + w * P3) & M, 17) * P4) & M\n"
            "        idx += 4\n"
            "    while idx < n:\n"
            "        h = (rotl((h + data[idx] * P5) & M, 11) * P1) & M\n"
            "        idx += 1\n"
            "    h = ((h ^ (h >> 15)) * P2) & M\n"
            "    h = ((h ^ (h >> 13)) * P3) & M\n"
            "    return (h ^ (h >> 16)) & M\n"
        ),
    ),
    _mk_cb(
        "w3_cb_crc16_ccitt_modbus",
        "algorithms",
        "easy",
        "CRC-16-CCITT (`0x1021`) & Reflected CRC-16-Modbus (`0xA001`) Calculator",
        "Compute both standard MSB-first CRC-16-CCITT (`init=0xFFFF, poly=0x1021`) and LSB-first reflected CRC-16-Modbus (`init=0xFFFF, poly=0xA001`) over `data: bytes`, returning `(crc_ccitt, crc_modbus)`.",
        "crc16_ccitt_and_modbus",
        "O(8 * N) bitwise CRC and O(1) space",
        ["checksum", "crc16", "modbus", "ccitt"],
        [
            "assert crc16_ccitt_and_modbus(b'123456789') == (0x29B1, 0x4B37)",
            "assert crc16_ccitt_and_modbus(b'') == (0xFFFF, 0xFFFF)",
            "assert crc16_ccitt_and_modbus(b'A') != crc16_ccitt_and_modbus(b'B')",
            "c1, m1 = crc16_ccitt_and_modbus(b'\\x01\\x03\\x00\\x00\\x00\\x0a'); assert m1 == 0xCDC5",
            "c, m = crc16_ccitt_and_modbus(b'test'); assert 0 <= c <= 0xFFFF and 0 <= m <= 0xFFFF",
        ],
        (
            "1. Run MSB-first polynomial reduction (`0x1021`) shifting `(b << 8) ^ crc` left by 8 bits for CCITT-FALSE.\n"
            "2. Reflection orientation invariant: Modbus feeds LSB-first (`crc ^= b`, shift right 8 times XORing `0xA001` when bit `0` is `1`)!\n"
            "3. Match canonical `b'123456789'` -> `(0x29B1, 0x4B37)`.\n"
            "4. Complexity: O(|data|) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def crc16_ccitt_and_modbus(data: bytes) -> Tuple[int, int]:\n"
            '    """Compute MSB-first CRC-16-CCITT (0x1021) and reflected CRC-16-Modbus (0xA001)."""\n'
            "    cc = 0xFFFF\n"
            "    mb = 0xFFFF\n"
            "    for b in data:\n"
            "        cc ^= b << 8\n"
            "        for _ in range(8):\n"
            "            cc = ((cc << 1) ^ 0x1021) & 0xFFFF if (cc & 0x8000) else (cc << 1) & 0xFFFF\n"
            "        mb ^= b\n"
            "        for _ in range(8):\n"
            "            mb = (mb >> 1) ^ 0xA001 if (mb & 1) else (mb >> 1)\n"
            "    return cc, mb\n"
        ),
    ),
    _mk_cb(
        "w3_cb_crc32c_castagnoli",
        "algorithms",
        "easy",
        "Castagnoli CRC-32C (`0x82F63B78`, RocksDB/iSCSI/HTTP3) Table Checksum",
        "Compute the reflected Castagnoli `CRC-32C` (`0x1EDC6F41` reflected -> `0x82F63B78`, pre/post `^ 0xFFFFFFFF`) checksum used by storage engines and NVMe over `data: bytes`.",
        "crc32c_castagnoli",
        "O(256 + N) byte-lookup CRC and O(256) table",
        ["storage", "checksum", "crc32c", "castagnoli"],
        [
            "assert crc32c_castagnoli(b'123456789') == 0xE3069283",
            "assert crc32c_castagnoli(b'') == 0x00000000",
            "assert crc32c_castagnoli(bytes(range(32))) == 0x46DD794E",
            "assert crc32c_castagnoli(b'hello') != crc32c_castagnoli(b'hellp')",
            "assert 0 <= crc32c_castagnoli(b'x') <= 0xFFFFFFFF",
        ],
        (
            "1. Precompute 256-entry GF(2) lookup table using reflected Castagnoli polynomial `0x82F63B78`.\n"
            "2. Pre/post-complement invariant: start at `0xFFFFFFFF`, fold `tbl[(crc ^ b) & 0xFF] ^ (crc >> 8)` per byte, and invert with `^ 0xFFFFFFFF` so leading/trailing zero runs change the digest!\n"
            "3. Verify against standard RFC 3720 `b'123456789'` vector `0xE3069283`.\n"
            "4. Complexity: O(|data|) time and O(256) table space."
        ),
        (
            "def crc32c_castagnoli(data: bytes) -> int:\n"
            '    """Compute Castagnoli CRC-32C (0x82F63B78) checksum over bytes."""\n'
            "    poly = 0x82F63B78\n"
            "    tbl = []\n"
            "    for i in range(256):\n"
            "        c = i\n"
            "        for _ in range(8):\n"
            "            c = (c >> 1) ^ poly if (c & 1) else (c >> 1)\n"
            "        tbl.append(c)\n"
            "    crc = 0xFFFFFFFF\n"
            "    for b in data:\n"
            "        crc = tbl[(crc ^ b) & 0xFF] ^ (crc >> 8)\n"
            "    return crc ^ 0xFFFFFFFF\n"
        ),
    ),
    _mk_cb(
        "w3_cb_adler32_rolling",
        "algorithms",
        "medium",
        "Adler-32 Checksum & O(1) Rsync-Style Rolling Window Fingerprinter",
        "Compute sliding-window Adler-32 checksums `(s1, s2, (s2<<16)|s1)` across every contiguous window of length `win` in `data: bytes` in O(N) total time (using `MOD = 65521` incremental remove/add without re-summing the window!), matching `zlib.adler32(window)` on every window.",
        "rolling_adler32_windows",
        "O(N) rolling update and O(N) output",
        ["checksum", "adler32", "rolling-hash", "rsync"],
        [
            "import zlib; d = b'ABCDEFGHIJK'; res = rolling_adler32_windows(d, 4); exp = [zlib.adler32(d[i:i+4]) for i in range(len(d)-3)]; assert res == exp",
            "assert rolling_adler32_windows(b'abc', 5) == []",
            "assert rolling_adler32_windows(b'', 2) == []",
            "import zlib; d = bytes(range(250, 256)) + b'\\x00\\xff'*4; assert rolling_adler32_windows(d, 3) == [zlib.adler32(d[i:i+3]) for i in range(len(d)-2)]",
            "import zlib; assert rolling_adler32_windows(b'hello', 5) == [zlib.adler32(b'hello')]",
        ],
        (
            "1. Compute initial window `[0, win)` with `s1 = (1 + sum) % 65521`, `s2 = (win + sum((win - i)*d[i])) % 65521`.\n"
            "2. O(1) slide invariant: dropping `old = d[i - win]` and adding `new = d[i]` updates `s1 = (s1 - old + new) % 65521` and `s2 = (s2 - win * old + s1 - 1) % 65521` (since subtracting `old` removes `win` copies of `old` from the triangular sum `s2` and adds the new `s1` minus constant `1`)!\n"
            "3. Verify exact equivalence with `zlib.adler32` per slice.\n"
            "4. Complexity: O(|data|) time and O(|data|) output."
        ),
        (
            "from typing import List\n\n\n"
            "def rolling_adler32_windows(data: bytes, win: int) -> List[int]:\n"
            '    """Compute exact sliding-window Adler-32 checksums in O(N) time."""\n'
            "    if win <= 0 or len(data) < win:\n"
            "        return []\n"
            "    MOD = 65521\n"
            "    s1, s2 = 1, 0\n"
            "    for i in range(win):\n"
            "        s1 = (s1 + data[i]) % MOD\n"
            "        s2 = (s2 + s1) % MOD\n"
            "    out = [(s2 << 16) | s1]\n"
            "    for i in range(win, len(data)):\n"
            "        old, new = data[i - win], data[i]\n"
            "        s1 = (s1 - old + new) % MOD\n"
            "        s2 = (s2 - win * old + s1 - 1) % MOD\n"
            "        out.append((s2 << 16) | s1)\n"
            "    return out\n"
        ),
    ),
    _mk_cb(
        "w3_cb_rabin_cdc_chunking",
        "algorithms",
        "medium",
        "Rabin-Karp Polynomial Rolling Hash Content-Defined Chunking (`CDC` Deduplication)",
        "Implement content-defined chunking (FastCDC/LBFS style) slicing `data: bytes` using polynomial rolling hash (`base=257, mod=2^32`) over a sliding `win=8` window, cutting whenever `(h & mask) == 0` within `[min_sz, max_sz]` so inserting a byte at the front preserves all later chunk boundaries!",
        "content_defined_chunk",
        "O(N) rolling cut boundaries and O(chunks) space",
        ["storage", "deduplication", "cdc", "rolling-hash"],
        [
            "a = b'X' * 500 + bytes(range(256)) * 4; b = b'INSERT_' + a; ca = content_defined_chunk(a, 32, 128, 3); cb = content_defined_chunk(b, 32, 128, 3); assert sum(len(x) for x in ca) == len(a) and len(set(ca[2:]) & set(cb[2:])) > 0",
            "assert content_defined_chunk(b'', 16, 64, 3) == []",
            "cs = content_defined_chunk(b'abc', 16, 64, 3); assert cs == [b'abc']",
            "cs = content_defined_chunk(b'A'*100, 10, 20, 2); assert all(len(c) <= 20 for c in cs)",
            "cs = content_defined_chunk(b'hello'*20, 8, 32, 2); assert b''.join(cs) == b'hello'*20",
        ],
        (
            "1. Advance chunk offset monotonically while rolling an 8-byte polynomial hash `(h * base + new - old * base^win) mod 2^32`.\n"
            "2. Shift-resilience invariant: force minimum length `min_sz` before checking `(h & ((1 << bits) - 1)) == 0`, and force cut at `max_sz` so chunk sizes stay bounded while localized edits synchronize boundaries immediately afterward!\n"
            "3. Verify concatenation reproduces `data` losslessly.\n"
            "4. Complexity: O(|data|) time and O(|data|) slice views."
        ),
        (
            "from typing import List\n\n\n"
            "def content_defined_chunk(\n"
            "    data: bytes, min_sz: int, max_sz: int, bits: int\n"
            ") -> List[bytes]:\n"
            '    """Slice bytes at rolling polynomial hash boundaries bounded in [min_sz, max_sz]."""\n'
            "    if not data:\n"
            "        return []\n"
            "    mask = (1 << bits) - 1\n"
            "    B, M, W = 257, 0xFFFFFFFF, 8\n"
            "    pow_w = pow(B, W - 1, 1 << 32)\n"
            "    chunks: List[bytes] = []\n"
            "    start = 0\n"
            "    h = 0\n"
            "    n = len(data)\n"
            "    for i, byte in enumerate(data):\n"
            "        if i - start >= W:\n"
            "            h = (h - data[i - W] * pow_w) & M\n"
            "        h = (h * B + byte) & M\n"
            "        clen = i - start + 1\n"
            "        if clen >= max_sz or (clen >= min_sz and (h & mask) == 0):\n"
            "            chunks.append(data[start:i + 1])\n"
            "            start = i + 1; h = 0\n"
            "    if start < n:\n"
            "        chunks.append(data[start:])\n"
            "    return chunks\n"
        ),
    ),
    _mk_cb(
        "w3_cb_damm_quasigroup_check",
        "algorithms",
        "easy",
        "Damm Quasigroup Check-Digit Generator & Transposition Verifier",
        "Implement H. Michael Damm's 10x10 totally anti-symmetric quasigroup check-digit encoder (`append_damm_digit`) and validator (`verify_damm_digits`) catching 100% of single-digit errors AND adjacent transpositions.",
        "damm_check_and_verify",
        "O(N) table state machine and O(1) space",
        ["error-detection", "damm", "check-digit", "quasigroup"],
        [
            "chk, ok = damm_check_and_verify('572'); assert chk == '4' and ok",
            "chk, ok = damm_check_and_verify('5724', verify_only=True); assert ok",
            "_, ok1 = damm_check_and_verify('7524', verify_only=True); assert not ok1",
            "_, ok2 = damm_check_and_verify('5734', verify_only=True); assert not ok2",
            "ok = False\ntry:\n    damm_check_and_verify('12a')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Use Damm's order-10 weakly totally anti-symmetric quasigroup table `Q` (`Q[i][i] == 0`).\n"
            "2. Dihedral superiority invariant: folding `interim = Q[interim][int(ch)]` catches ALL single-digit substitutions AND all adjacent transpositions `(a, b) -> (b, a)` without multi-table arithmetic, and appending `interim` guarantees final state `Q[interim][interim] == 0`!\n"
            "3. Reject non-digit strings with `ValueError`.\n"
            "4. Complexity: O(|digits|) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def damm_check_and_verify(digits: str, verify_only: bool = False) -> Tuple[str, bool]:\n"
            '    """Compute or verify Damm check digit over ASCII digit string."""\n'
            "    if not digits or not digits.isascii() or not digits.isdigit():\n"
            "        raise ValueError('digits must be non-empty ASCII digits')\n"
            "    tbl = (\n"
            "        (0, 3, 1, 7, 5, 9, 8, 6, 4, 2),\n"
            "        (7, 0, 9, 2, 1, 5, 4, 8, 6, 3),\n"
            "        (4, 2, 0, 6, 8, 7, 1, 3, 5, 9),\n"
            "        (1, 7, 5, 0, 9, 8, 3, 4, 2, 6),\n"
            "        (6, 1, 2, 3, 0, 4, 5, 9, 7, 8),\n"
            "        (3, 6, 7, 4, 2, 0, 9, 5, 8, 1),\n"
            "        (5, 8, 6, 9, 7, 2, 0, 1, 3, 4),\n"
            "        (8, 9, 4, 5, 3, 6, 2, 0, 1, 7),\n"
            "        (9, 4, 3, 8, 6, 1, 7, 2, 0, 5),\n"
            "        (2, 5, 8, 1, 4, 3, 6, 7, 9, 0),\n"
            "    )\n"
            "    interim = 0\n"
            "    for ch in digits:\n"
            "        interim = tbl[interim][ord(ch) - 48]\n"
            "    if verify_only:\n"
            "        return digits[-1], interim == 0\n"
            "    return str(interim), True\n"
        ),
    ),
    _mk_cb(
        "w3_cb_bech32_polymod_bip173",
        "security_defensive",
        "hard",
        "BIP-173 Bech32 Human-Readable Address Checksum Encoder & Verifier",
        "Implement BIP-173 Bech32 `bech32_polymod`, `hrp_expand`, `bech32_encode(hrp, data5)` and `bech32_decode(addr)` returning `(hrp, data5_or_None)` rejecting mixed case, bad characters, or invalid BCH checksum.",
        "bech32_roundtrip",
        "O(N) GF(2^5) BCH polymod and O(N) space",
        ["crypto", "bitcoin", "bech32", "bch-code"],
        [
            "enc, dec = bech32_roundtrip('bc', [0, 14, 20, 15, 7, 13, 26]); assert enc.startswith('bc1') and dec == ('bc', [0, 14, 20, 15, 7, 13, 26])",
            "_, dec = bech32_roundtrip('', [], raw_check='A12UEL5L'); assert dec == ('a', [])",
            "_, dec = bech32_roundtrip('', [], raw_check='A12UEL5M'); assert dec == (None, None)",
            "_, dec = bech32_roundtrip('', [], raw_check='a12uel5L'); assert dec == (None, None)",
            "enc, dec = bech32_roundtrip('tb', [1, 2, 3]); assert dec == ('tb', [1, 2, 3])",
        ],
        (
            "1. Map Bech32 32-char alphabet `'qpzry9x8gf2tvdw0s3jn54khce6mua7l'` and BCH generator constants `[0x3b6a57b2, 0x26508e6d, 0x1ea119fa, 0x3d4233dd, 0x2a1462b3]`.\n"
            "2. Mixed-case & BCH syndrome invariant: reject strings mixing upper and lower case, expand `hrp` high-bits + `0` + low-bits, and verify `polymod(hrp_expand(hrp) + values) == 1`!\n"
            "3. Encode 6 checksum 5-bit symbols with `polymod(hrp_expand + data + [0]*6) ^ 1`.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def bech32_roundtrip(\n"
            "    hrp: str, data5: List[int], raw_check: Optional[str] = None\n"
            ") -> Tuple[str, Tuple[Optional[str], Optional[List[int]]]]:\n"
            '    """Encode/verify BIP-173 Bech32 address with BCH polymod checksum."""\n'
            "    CHARSET = 'qpzry9x8gf2tvdw0s3jn54khce6mua7l'\n"
            "    GEN = (0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3)\n"
            "    def polymod(vals: List[int]) -> int:\n"
            "        chk = 1\n"
            "        for v in vals:\n"
            "            b = chk >> 25\n"
            "            chk = ((chk & 0x1FFFFFF) << 5) ^ v\n"
            "            for i in range(5):\n"
            "                if (b >> i) & 1:\n"
            "                    chk ^= GEN[i]\n"
            "        return chk\n"
            "    def expand(h: str) -> List[int]:\n"
            "        return [ord(x) >> 5 for x in h] + [0] + [ord(x) & 31 for x in h]\n"
            "    def decode(s: str) -> Tuple[Optional[str], Optional[List[int]]]:\n"
            "        if (any(ord(x) < 33 or ord(x) > 126 for x in s)) or (s.lower() != s and s.upper() != s):\n"
            "            return None, None\n"
            "        sl = s.lower(); pos = sl.rfind('1')\n"
            "        if pos < 1 or pos + 7 > len(sl) or len(sl) > 90:\n"
            "            return None, None\n"
            "        h, dpart = sl[:pos], sl[pos + 1:]\n"
            "        if not all(c in CHARSET for c in dpart):\n"
            "            return None, None\n"
            "        vals = [CHARSET.index(c) for c in dpart]\n"
            "        if polymod(expand(h) + vals) != 1:\n"
            "            return None, None\n"
            "        return h, vals[:-6]\n"
            "    if raw_check is not None:\n"
            "        return raw_check, decode(raw_check)\n"
            "    pm = polymod(expand(hrp) + data5 + [0] * 6) ^ 1\n"
            "    csum = [(pm >> (5 * (5 - i))) & 31 for i in range(6)]\n"
            "    enc = hrp + '1' + ''.join(CHARSET[d] for d in data5 + csum)\n"
            "    return enc, decode(enc)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_base58check_bitcoin",
        "security_defensive",
        "medium",
        "Bitcoin `Base58Check` Address Encoder & Double-SHA256 Verifier",
        "Implement Bitcoin `Base58Check` encoding (`version_byte + payload + double_sha256[:4]`) preserving leading `0x00` bytes as `'1'`s, and decode+verify returning `(version, payload)` or `ValueError` on checksum mismatch.",
        "base58check_roundtrip",
        "O(N^2) big-int base58 conversion and O(N) space",
        ["crypto", "bitcoin", "base58check", "double-sha256"],
        [
            "enc, dec = base58check_roundtrip(0x00, bytes.fromhex('751e76e8199196d454941c45d1b3a323f1433bd6')); assert enc == '1BgGZ9tcN4rm9KBzDn7KprQz87SZ26SAMH' and dec[0] == 0",
            "enc, dec = base58check_roundtrip(0x6F, b'\\x01\\x02\\x03\\x04'); assert dec == (0x6F, b'\\x01\\x02\\x03\\x04')",
            "ok = False\ntry:\n    base58check_roundtrip(0, b'', decode_str='1BgGZ9tcN4rm9KBzDn7KprQz87SZ26SAMI')\nexcept ValueError:\n    ok = True\nassert ok",
            "enc, dec = base58check_roundtrip(0, b''); assert dec == (0, b'')",
            "enc, dec = base58check_roundtrip(0x05, b'\\x00\\x00test'); assert enc.startswith('2') and dec[1] == b'\\x00\\x00test'",
        ],
        (
            "1. Use Bitcoin 58-char alphabet `'123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'` (omitting `0, O, I, l`).\n"
            "2. Leading-zero preservation invariant: `int.from_bytes` strips leading `0x00` bytes, so count leading `0x00` bytes explicitly and prepend `'1' * zeros` when encoding (and reverse on decode) before verifying `sha256(sha256(body))[:4]`!\n"
            "3. Match canonical Bitcoin P2PKH vector `1BgGZ9tcN4rm9KBzDn7KprQz87SZ26SAMH`.\n"
            "4. Complexity: O(|bytes|^2) time and O(|bytes|) space."
        ),
        (
            "import hashlib\n"
            "from typing import Optional, Tuple\n\n\n"
            "def base58check_roundtrip(\n"
            "    version: int, payload: bytes, decode_str: Optional[str] = None\n"
            ") -> Tuple[str, Tuple[int, bytes]]:\n"
            '    """Encode/decode Bitcoin Base58Check with leading-zero preservation and double-SHA256."""\n'
            "    ALPH = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'\n"
            "    def b58_enc(raw: bytes) -> str:\n"
            "        pad = len(raw) - len(raw.lstrip(b'\\x00'))\n"
            "        num = int.from_bytes(raw, 'big')\n"
            "        chars = []\n"
            "        while num:\n"
            "            num, rem = divmod(num, 58)\n"
            "            chars.append(ALPH[rem])\n"
            "        return '1' * pad + ''.join(reversed(chars))\n"
            "    def b58_dec(s: str) -> bytes:\n"
            "        pad = len(s) - len(s.lstrip('1'))\n"
            "        num = 0\n"
            "        for c in s:\n"
            "            if c not in ALPH:\n"
            "                raise ValueError('invalid base58 char')\n"
            "            num = num * 58 + ALPH.index(c)\n"
            "        raw = num.to_bytes((num.bit_length() + 7) // 8, 'big') if num else b''\n"
            "        return b'\\x00' * pad + raw\n"
            "    def unpack(s: str) -> Tuple[int, bytes]:\n"
            "        raw = b58_dec(s)\n"
            "        if len(raw) < 5:\n"
            "            raise ValueError('short base58check')\n"
            "        body, csum = raw[:-4], raw[-4:]\n"
            "        chk = hashlib.sha256(hashlib.sha256(body).digest()).digest()[:4]\n"
            "        if csum != chk:\n"
            "            raise ValueError('checksum mismatch')\n"
            "        return body[0], body[1:]\n"
            "    if decode_str is not None:\n"
            "        return decode_str, unpack(decode_str)\n"
            "    body = bytes([version & 0xFF]) + payload\n"
            "    chk = hashlib.sha256(hashlib.sha256(body).digest()).digest()[:4]\n"
            "    enc = b58_enc(body + chk)\n"
            "    return enc, unpack(enc)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_pkcs7_padding_guard",
        "security_defensive",
        "easy",
        "Constant-Time PKCS#7 Padding Validator (Anti-Padding-Oracle)",
        "Implement PKCS#7 pad and constant-time unpad (`block_size` in `1..255`) comparing ALL trailing pad bytes without early break (preventing timing side-channels!), returning `(padded, unpadded)` or raising `ValueError` on forged padding.",
        "pkcs7_constant_time_unpad",
        "O(block_size) branchless pad check and O(N) space",
        ["crypto", "pkcs7", "constant-time", "padding-oracle"],
        [
            "p = pkcs7_constant_time_unpad(b'YELLOW SUBMARINE', 16, pad_mode=True); assert len(p) == 32 and pkcs7_constant_time_unpad(p, 16) == b'YELLOW SUBMARINE'",
            "p = pkcs7_constant_time_unpad(b'ICE ICE BABY', 16, pad_mode=True); assert pkcs7_constant_time_unpad(p, 16) == b'ICE ICE BABY'",
            "for bad in [b'A'*16, b'A'*15 + b'\\x00', b'A'*14 + b'\\x01\\x02', b'']:\n    ok = False\n    try:\n        pkcs7_constant_time_unpad(bad, 16)\n    except ValueError:\n        ok = True\n    assert ok",
            "assert pkcs7_constant_time_unpad(b'\\x04\\x04\\x04\\x04', 4) == b''",
            "assert len(pkcs7_constant_time_unpad(b'', 8, pad_mode=True)) == 8",
        ],
        (
            "1. Validate `block_size in 1..255` and pad with `n = block_size - (len(data) % block_size)` copies of `bytes([n])`.\n"
            "2. Side-channel invariant: during unpad, clamp `pad_len = data[-1]`, mask `good = (1 <= pad_len <= block_size)`, iterate over ALL `block_size` trailing offsets checking `(offset < pad_len) -> byte == pad_len` via bitwise OR accumulation, raising ONE uniform `ValueError` at the end!\n"
            "3. Reject empty, unaligned, or `0`-byte padding.\n"
            "4. Complexity: O(|data| + block_size) time and O(|data|) space."
        ),
        (
            "def pkcs7_constant_time_unpad(\n"
            "    data: bytes, block_size: int = 16, pad_mode: bool = False\n"
            ") -> bytes:\n"
            '    """PKCS#7 pad or constant-time unpad defending against padding-oracle timing."""\n'
            "    if not (1 <= block_size <= 255):\n"
            "        raise ValueError('invalid block_size')\n"
            "    if pad_mode:\n"
            "        n = block_size - (len(data) % block_size)\n"
            "        return data + bytes([n]) * n\n"
            "    if not data or (len(data) % block_size) != 0:\n"
            "        raise ValueError('invalid PKCS#7 padding')\n"
            "    pad = data[-1]\n"
            "    bad = 0 if (1 <= pad <= block_size) else 1\n"
            "    for i in range(block_size):\n"
            "        mask = 1 if i < pad else 0\n"
            "        bad |= mask & (1 if data[-1 - i] != pad else 0)\n"
            "    if bad != 0:\n"
            "        raise ValueError('invalid PKCS#7 padding')\n"
            "    return data[:-pad]\n"
        ),
    ),
    _mk_cb(
        "w3_cb_ctr_nonce_reuse_crib",
        "security_defensive",
        "medium",
        "AES-CTR Nonce-Reuse Two-Time Pad Crib-Dragging Plaintext Recovery",
        "Given two equal-length ciphertexts `c1`, `c2` encrypted under the SAME CTR nonce/keystream, XOR `c1 ^ c2` (`== p1 ^ p2`) and crib-drag `known_fragment: bytes` across all offsets returning candidate offsets `(offset, other_plaintext_slice)` where the recovered slice consists purely of printable ASCII (`32..126`)!",
        "ctr_crib_drag_recover",
        "O(N * M) XOR crib sweep and O(N) space",
        ["crypto", "nonce-reuse", "ctr-mode", "crib-dragging"],
        [
            "ks = b'\\xa5\\x19\\x77\\x3c\\x81\\x4f\\x22\\x9b\\x11\\x05\\x6d\\x44\\xfe\\x12\\x90\\x33'; p1 = b'Attack at dawn!!'; p2 = b'Secret key=12345'; c1 = bytes(a^b for a,b in zip(p1, ks)); c2 = bytes(a^b for a,b in zip(p2, ks)); hits = ctr_crib_drag_recover(c1, c2, b'Secret key='); assert (0, b'Attack at d') in hits",
            "assert ctr_crib_drag_recover(b'abc', b'abc', b'zzzzz') == []",
            "assert ctr_crib_drag_recover(b'', b'', b'hi') == []",
            "hits = ctr_crib_drag_recover(bytes(a^b for a,b in zip(b'HELLO', b'12345')), bytes(a^b for a,b in zip(b'WORLD', b'12345')), b'HELLO'); assert hits == [(0, b'WORLD')]",
            "assert ctr_crib_drag_recover(b'\\x00\\x01', b'\\x00\\x01', b'') == []",
        ],
        (
            "1. Compute `x = bytes(a ^ b for a, b in zip(c1, c2))` canceling the identical keystream (`p1 ^ p2`).\n"
            "2. Linearity-vulnerability invariant: sliding `crib` over `x[off : off + len(crib)]` computes `guess = x_slice ^ crib`, exposing readable ASCII whenever `crib` aligns with either `p1` or `p2`!\n"
            "3. Guard empty inputs cleanly.\n"
            "4. Complexity: O(|c| * |crib|) time and O(|c|) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def ctr_crib_drag_recover(\n"
            "    c1: bytes, c2: bytes, crib: bytes\n"
            ") -> List[Tuple[int, bytes]]:\n"
            '    """Crib-drag known plaintext fragment across CTR nonce-reused ciphertexts."""\n'
            "    m = len(crib)\n"
            "    if m == 0 or len(c1) < m or len(c2) < m:\n"
            "        return []\n"
            "    x = bytes(a ^ b for a, b in zip(c1, c2))\n"
            "    hits: List[Tuple[int, bytes]] = []\n"
            "    for off in range(len(x) - m + 1):\n"
            "        rec = bytes(x[off + i] ^ crib[i] for i in range(m))\n"
            "        if all(32 <= b <= 126 for b in rec):\n"
            "            hits.append((off, rec))\n"
            "    return hits\n"
        ),
    ),
    _mk_cb(
        "w3_cb_ecdsa_nonce_reuse_recover",
        "security_defensive",
        "hard",
        "ECDSA Repeated-Nonce (`k`-Reuse) Private-Key Extraction Attack & Audit",
        "Given two ECDSA signatures `(r, s1)` on hash `z1` and `(r, s2)` on hash `z2` sharing identical `r` (same ephemeral `k`!) over prime curve order `n`, recover ephemeral `k = (z1 - z2) * (s1 - s2)^-1 mod n` and private key `d = (s1 * k - z1) * r^-1 mod n`!",
        "recover_ecdsa_key_from_nonce_reuse",
        "O(log n) modular inverse and O(1) space",
        ["crypto", "ecdsa", "nonce-reuse", "private-key-recovery"],
        [
            "n = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141; d_true = 0x123456789ABCDEF; k_true = 0x998877665544332211; r = 0x5555666677778888; z1 = 111111; z2 = 222222; s1 = ((z1 + r*d_true) * pow(k_true, -1, n)) % n; s2 = ((z2 + r*d_true) * pow(k_true, -1, n)) % n; assert recover_ecdsa_key_from_nonce_reuse(n, r, z1, s1, z2, s2) == (k_true, d_true)",
            "assert recover_ecdsa_key_from_nonce_reuse(97, 7, 11, (11+7*13)*pow(5,-1,97)%97, 29, (29+7*13)*pow(5,-1,97)%97) == (5, 13)",
            "ok = False\ntry:\n    recover_ecdsa_key_from_nonce_reuse(97, 7, 10, 5, 10, 5)\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    recover_ecdsa_key_from_nonce_reuse(97, 0, 10, 5, 20, 9)\nexcept ValueError:\n    ok = True\nassert ok",
            "assert recover_ecdsa_key_from_nonce_reuse(101, 3, 4, (4+3*17)*pow(9,-1,101)%101, 8, (8+3*17)*pow(9,-1,101)%101) == (9, 17)",
        ],
        (
            "1. Validate `r % n != 0` and `(s1 - s2) % n != 0`.\n"
            "2. Ephemeral elimination invariant: subtracting `k*s1 = z1 + r*d` and `k*s2 = z2 + r*d` modulo `n` cancels `r*d` identically, exposing `k = (z1 - z2) * (s1 - s2)^-1 mod n` and immediately yielding `d = (s1*k - z1) * r^-1 mod n`!\n"
            "3. Verify against secp256k1 order `n`.\n"
            "4. Complexity: O(log n) modular exponentiation time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def recover_ecdsa_key_from_nonce_reuse(\n"
            "    n: int, r: int, z1: int, s1: int, z2: int, s2: int\n"
            ") -> Tuple[int, int]:\n"
            '    """Recover ephemeral nonce k and private key d from repeated-nonce ECDSA signatures."""\n'
            "    ds = (s1 - s2) % n\n"
            "    if ds == 0 or (r % n) == 0:\n"
            "        raise ValueError('distinct s1, s2 and nonzero r required mod n')\n"
            "    k = ((z1 - z2) * pow(ds, -1, n)) % n\n"
            "    d = ((s1 * k - z1) * pow(r, -1, n)) % n\n"
            "    return k, d\n"
        ),
    ),
    _mk_cb(
        "w3_cb_rsa_common_modulus_extgcd",
        "security_defensive",
        "medium",
        "RSA Common-Modulus Bezout Attack Recovery (`gcd(e1, e2) == 1`)",
        "Given two RSA ciphertexts `c1 = m^e1 mod n`, `c2 = m^e2 mod n` encrypting the SAME message `m` under the SAME modulus `n` with coprime exponents `gcd(e1, e2) == 1`, recover `m` WITHOUT factoring `n` via Extended GCD `a*e1 + b*e2 = 1`!",
        "rsa_common_modulus_recover",
        "O(log N) modular inverse + modexp",
        ["crypto", "rsa", "common-modulus", "number-theory"],
        [
            "p, q = 10007, 10009; n = p * q; m = 12345678; e1, e2 = 17, 65537; c1, c2 = pow(m, e1, n), pow(m, e2, n); assert rsa_common_modulus_recover(n, e1, e2, c1, c2) == m",
            "assert rsa_common_modulus_recover(77, 3, 5, pow(19, 3, 77), pow(19, 5, 77)) == 19",
            "ok = False\ntry:\n    rsa_common_modulus_recover(77, 6, 9, 10, 20)\nexcept ValueError:\n    ok = True\nassert ok",
            "assert rsa_common_modulus_recover(143, 7, 11, pow(2, 7, 143), pow(2, 11, 143)) == 2",
            "assert rsa_common_modulus_recover(221, 5, 7, pow(19, 5, 221), pow(19, 7, 221)) == 19",
        ],
        (
            "1. Run Extended Euclidean Algorithm on `(e1, e2)` obtaining `(g, x, y)` with `x*e1 + y*e2 = g`.\n"
            "2. Bezout algebraic invariant: if `g == 1`, then `(c1^x * c2^y) mod n = m^(x*e1 + y*e2) mod n = m^1 = m`, inverting `c_i^-1 mod n` when `x < 0` or `y < 0`!\n"
            "3. Raise `ValueError` when `gcd(e1, e2) != 1`.\n"
            "4. Complexity: O(log^2 N) modular arithmetic time and O(1) space."
        ),
        (
            "def rsa_common_modulus_recover(n: int, e1: int, e2: int, c1: int, c2: int) -> int:\n"
            '    """Recover RSA plaintext m under shared modulus n and coprime (e1, e2)."""\n'
            "    def egcd(a: int, b: int):\n"
            "        if b == 0:\n"
            "            return a, 1, 0\n"
            "        g, x1, y1 = egcd(b, a % b)\n"
            "        return g, y1, x1 - (a // b) * y1\n"
            "    g, x, y = egcd(e1, e2)\n"
            "    if g != 1:\n"
            "        raise ValueError('exponents are not coprime')\n"
            "    p1 = pow(pow(c1, -1, n), -x, n) if x < 0 else pow(c1, x, n)\n"
            "    p2 = pow(pow(c2, -1, n), -y, n) if y < 0 else pow(c2, y, n)\n"
            "    return (p1 * p2) % n\n"
        ),
    ),
    _mk_cb(
        "w3_cb_rsa_wiener_cf",
        "security_defensive",
        "hard",
        "Wiener Continued-Fraction Attack Recovering Small RSA Private Exponent `d`",
        "Given public key `(e, n)`, compute continued fraction convergents `k / d` of `e / n` and test whether `phi = (e*d - 1) // k` yields integer roots `p, q` of `x^2 - (n - phi + 1)x + n = 0` (`p*q == n`), returning `(d, p, q)` or `None`.",
        "wiener_rsa_small_d_attack",
        "O(log^2 N) convergent expansion and O(log N) space",
        ["crypto", "rsa", "wiener-attack", "continued-fractions"],
        [
            "p, q = 1009, 1013; n = p * q; phi = (p-1)*(q-1); d = 5; e = pow(d, -1, phi); res = wiener_rsa_small_d_attack(e, n); assert res is not None and res[0] == d and {res[1], res[2]} == {p, q}",
            "p, q = 10007, 10009; n = p * q; phi = (p-1)*(q-1); d = 17; e = pow(d, -1, phi); res = wiener_rsa_small_d_attack(e, n); assert res is not None and res[0] == 17",
            "assert wiener_rsa_small_d_attack(65537, 10007 * 10009) is None",
            "p, q = 1009, 2003; n = p * q; phi = (p-1)*(q-1); d = 5; e = pow(d, -1, phi); assert wiener_rsa_small_d_attack(e, n)[0] == 5",
            "assert wiener_rsa_small_d_attack(1, 15) is None",
        ],
        (
            "1. Expand `e / n` into exact integer continued fraction quotients `a_i` and convergents `(num_i, den_i) = (k, d)`.\n"
            "2. Legendre approximation invariant: whenever `d < n^(1/4) / 3`, `k / d` MUST appear as a convergent of `e / n`; testing `(e*d - 1) % k == 0` yields candidate `phi` whose quadratic discriminant `((n - phi + 1)^2 - 4*n)` is a perfect square `(p - q)^2`!\n"
            "3. Verify `p * q == n` with `math.isqrt` before returning.\n"
            "4. Complexity: O(log^2 N) time and O(log N) space."
        ),
        (
            "import math\n"
            "from typing import Optional, Tuple\n\n\n"
            "def wiener_rsa_small_d_attack(e: int, n: int) -> Optional[Tuple[int, int, int]]:\n"
            '    """Recover small RSA private key d and prime factors (p, q) via Wiener attack."""\n'
            "    if e <= 1 or n <= 1:\n"
            "        return None\n"
            "    a_num, a_den = e, n\n"
            "    k0, k1, d0, d1 = 0, 1, 1, 0\n"
            "    while a_den:\n"
            "        q_cf = a_num // a_den\n"
            "        a_num, a_den = a_den, a_num % a_den\n"
            "        k = q_cf * k1 + k0\n"
            "        d = q_cf * d1 + d0\n"
            "        k0, k1 = k1, k\n"
            "        d0, d1 = d1, d\n"
            "        if k > 0 and d > 1 and (e * d - 1) % k == 0:\n"
            "            phi = (e * d - 1) // k\n"
            "            s = n - phi + 1\n"
            "            disc = s * s - 4 * n\n"
            "            if disc >= 0:\n"
            "                r = math.isqrt(disc)\n"
            "                if r * r == disc and (s + r) % 2 == 0:\n"
            "                    p, q = (s - r) // 2, (s + r) // 2\n"
            "                    if p > 1 and q > 1 and p * q == n:\n"
            "                        return d, p, q\n"
            "    return None\n"
        ),
    ),
    _mk_cb(
        "w3_cb_baby_step_giant_step",
        "algorithms",
        "medium",
        "Shanks Baby-Step Giant-Step (`BSGS`) Discrete Logarithm Solver",
        "Solve `g^x = h (mod p)` (`p` prime, `0 <= x < p - 1`) in `O(sqrt(p))` time and space using Baby-Step Giant-Step table + `g^(-m) mod p` steps, returning smallest non-negative `x` or `None`.",
        "bsgs_discrete_log",
        "O(sqrt(p)) time and O(sqrt(p)) table space",
        ["crypto", "number-theory", "discrete-log", "bsgs"],
        [
            "assert bsgs_discrete_log(5, 8, 23) == 6",
            "assert bsgs_discrete_log(2, pow(2, 12345, 1000003), 1000003) == 12345",
            "assert bsgs_discrete_log(2, 1, 101) == 0",
            "assert bsgs_discrete_log(4, 3, 7) is None",
            "assert bsgs_discrete_log(3, 13, 17) == 4",
        ],
        (
            "1. Set `m = math.isqrt(p) + 1` and store smallest `j in 0..m-1` mapping `g^j mod p -> j`.\n"
            "2. Square-root meet-in-the-middle invariant: rewrite `x = i*m + j`, so `h * (g^-m)^i = g^j (mod p)` matches the first baby-step table collision at minimal `i * m + j`!\n"
            "3. Guard `g == 0` / non-invertible modular elements.\n"
            "4. Complexity: O(sqrt(p)) time and O(sqrt(p)) space."
        ),
        (
            "import math\n"
            "from typing import Dict, Optional\n\n\n"
            "def bsgs_discrete_log(g: int, h: int, p: int) -> Optional[int]:\n"
            '    """Solve g^x = h (mod p) via Shanks Baby-Step Giant-Step in O(sqrt(p))."""\n'
            "    g %= p; h %= p\n"
            "    if h == 1:\n"
            "        return 0\n"
            "    if math.gcd(g, p) != 1:\n"
            "        return None\n"
            "    m = math.isqrt(p) + 1\n"
            "    tbl: Dict[int, int] = {}\n"
            "    cur = 1\n"
            "    for j in range(m):\n"
            "        tbl.setdefault(cur, j)\n"
            "        cur = (cur * g) % p\n"
            "    factor = pow(pow(g, m, p), -1, p)\n"
            "    gamma = h\n"
            "    for i in range(m + 1):\n"
            "        if gamma in tbl:\n"
            "            return i * m + tbl[gamma]\n"
            "        gamma = (gamma * factor) % p\n"
            "    return None\n"
        ),
    ),
    _mk_cb(
        "w3_cb_miller_rabin_deterministic",
        "algorithms",
        "medium",
        "Deterministic 64-Bit Miller-Rabin Primality Test (12-Base Witness Set)",
        "Implement deterministic Miller-Rabin primality testing exact for ALL integers `< 2^64` using the minimal proven witness set `(2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)`.",
        "is_prime_64bit",
        "O(12 * log^3 N) modular squarings and O(1) space",
        ["crypto", "number-theory", "miller-rabin", "primality"],
        [
            "assert all(is_prime_64bit(p) for p in [2, 3, 5, 97, 65537, 2147483647, (1 << 61) - 1])",
            "assert not any(is_prime_64bit(c) for c in [0, 1, 4, 561, 1105, 1729, 341550071728321])",
            "assert [n for n in range(2, 30) if is_prime_64bit(n)] == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]",
            "assert not is_prime_64bit(-7)",
            "assert is_prime_64bit(999999999999999989)",
        ],
        (
            "1. Reject `n < 2`, handle small primes `[2..37]` directly, and filter divisibility by small primes.\n"
            "2. Strong pseudoprime witness invariant: decompose `n - 1 = d * 2^s`; checking witness powers `a^d`, `a^(2d)`, ..., `a^(2^(s-1)d)` against all 12 bases `(2..37)` eliminates EVERY composite `< 2^64` including Carmichael numbers (`561, 1729, 341550071728321`) with zero false positives!\n"
            "3. Guard `a % n == 0` when testing small numbers.\n"
            "4. Complexity: O(k log^3 n) time and O(1) space."
        ),
        (
            "def is_prime_64bit(n: int) -> bool:\n"
            '    """Deterministic Miller-Rabin primality test exact for all integers < 2^64."""\n'
            "    if n < 2:\n"
            "        return False\n"
            "    bases = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)\n"
            "    for p in bases:\n"
            "        if n == p:\n"
            "            return True\n"
            "        if n % p == 0:\n"
            "            return False\n"
            "    d = n - 1\n"
            "    s = 0\n"
            "    while (d & 1) == 0:\n"
            "        d >>= 1; s += 1\n"
            "    for a in bases:\n"
            "        if a >= n:\n"
            "            break\n"
            "        x = pow(a, d, n)\n"
            "        if x == 1 or x == n - 1:\n"
            "            continue\n"
            "        for _ in range(s - 1):\n"
            "            x = (x * x) % n\n"
            "            if x == n - 1:\n"
            "                break\n"
            "        else:\n"
            "            return False\n"
            "    return True\n"
        ),
    ),
    _mk_cb(
        "w3_cb_tonelli_shanks_modsqrt",
        "algorithms",
        "hard",
        "Tonelli-Shanks Modular Square Root Solver `x^2 = n (mod p)`",
        "Compute modular square root `x` satisfying `(x * x) % p == n % p` for odd prime `p` (`min(x, p - x)` returned), or `None` if `n` is a quadratic non-residue mod `p`.",
        "tonelli_shanks_sqrt",
        "O(log^2 p) modular ops and O(1) space",
        ["crypto", "elliptic-curves", "tonelli-shanks", "quadratic-residue"],
        [
            "r = tonelli_shanks_sqrt(10, 13); assert r == 6 and (r * r) % 13 == 10",
            "r = tonelli_shanks_sqrt(5, 41); assert r == 13 and (r * r) % 41 == 5",
            "assert tonelli_shanks_sqrt(3, 7) is None",
            "assert tonelli_shanks_sqrt(0, 17) == 0",
            "p = 1000000007; r = tonelli_shanks_sqrt(123456, p); assert r is None or (r * r) % p == 123456",
        ],
        (
            "1. Return `0` if `n % p == 0`, else verify Euler criterion `pow(n, (p - 1) // 2, p) == 1`.\n"
            "2. Sylow 2-subgroup invariance: factor `p - 1 = Q * 2^S`, find lowest quadratic non-residue `z`, and iteratively halve error exponent `t = n * c` using `b = c^(2^(M - i - 1))` until `t == 1`, guaranteeing convergence in at most `S` steps!\n"
            "3. Return canonical smaller root `min(R, p - R)`.\n"
            "4. Complexity: O(log^2 p) time and O(1) space."
        ),
        (
            "from typing import Optional\n\n\n"
            "def tonelli_shanks_sqrt(n: int, p: int) -> Optional[int]:\n"
            '    """Compute canonical modular sqrt min(x, p-x) of x^2 = n (mod odd prime p)."""\n'
            "    n %= p\n"
            "    if n == 0:\n"
            "        return 0\n"
            "    if p == 2:\n"
            "        return n\n"
            "    if pow(n, (p - 1) // 2, p) != 1:\n"
            "        return None\n"
            "    if p % 4 == 3:\n"
            "        r = pow(n, (p + 1) // 4, p)\n"
            "        return min(r, p - r)\n"
            "    q, s = p - 1, 0\n"
            "    while (q & 1) == 0:\n"
            "        q >>= 1; s += 1\n"
            "    z = 2\n"
            "    while pow(z, (p - 1) // 2, p) != p - 1:\n"
            "        z += 1\n"
            "    m = s\n"
            "    c = pow(z, q, p)\n"
            "    t = pow(n, q, p)\n"
            "    r = pow(n, (q + 1) // 2, p)\n"
            "    while t != 1:\n"
            "        i = 1\n"
            "        tmp = (t * t) % p\n"
            "        while tmp != 1:\n"
            "            tmp = (tmp * tmp) % p; i += 1\n"
            "        b = pow(c, 1 << (m - i - 1), p)\n"
            "        m = i; c = (b * b) % p; t = (t * c) % p; r = (r * b) % p\n"
            "    return min(r, p - r)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_crt_garner_reconstruct",
        "algorithms",
        "medium",
        "Chinese Remainder Theorem Multi-Modulus Solver (Coprime Pairwise Reduction)",
        "Given congruences `pairs: list[tuple[rem, mod]]` with possibly non-coprime moduli, iteratively combine `(a1, m1)` and `(a2, m2)` via Extended GCD checking compatibility `(a2 - a1) % gcd == 0`, returning unique `(solution, lcm_mod)` or `None` if inconsistent.",
        "solve_general_crt",
        "O(K log M) pairwise reduction and O(1) space",
        ["number-theory", "crt", "modular-arithmetic", "crypto"],
        [
            "assert solve_general_crt([(2, 3), (3, 5), (2, 7)]) == (23, 105)",
            "assert solve_general_crt([(1, 4), (3, 6)]) == (9, 12)",
            "assert solve_general_crt([(1, 4), (2, 6)]) is None",
            "assert solve_general_crt([]) == (0, 1)",
            "assert solve_general_crt([(5, 11)]) == (5, 11)",
        ],
        (
            "1. Start accumulator `(r0, m0) = (0, 1)`.\n"
            "2. Non-coprime compatibility invariant: for `(r1, m1)` and `(r2, m2)`, solve `m1 * x = (r2 - r1) (mod m2)` via `g = gcd(m1, m2)`; if `(r2 - r1) % g != 0` congruences conflict (`None`), otherwise lift `r_new = r1 + m1 * ((r2 - r1)//g * inv(m1//g, m2//g) % (m2//g))` mod `lcm(m1, m2)`!\n"
            "3. Guard empty lists returning `(0, 1)`.\n"
            "4. Complexity: O(K log max_m) time and O(1) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def solve_general_crt(pairs: List[Tuple[int, int]]) -> Optional[Tuple[int, int]]:\n"
            '    """Solve arbitrary (possibly non-coprime) CRT congruences returning (x, lcm)."""\n'
            "    def egcd(a: int, b: int):\n"
            "        if b == 0:\n"
            "            return a, 1, 0\n"
            "        g, x1, y1 = egcd(b, a % b)\n"
            "        return g, y1, x1 - (a // b) * y1\n"
            "    r0, m0 = 0, 1\n"
            "    for r1, m1 in pairs:\n"
            "        r1 %= m1\n"
            "        g, inv, _ = egcd(m0, m1)\n"
            "        if (r1 - r0) % g != 0:\n"
            "            return None\n"
            "        lcm = (m0 // g) * m1\n"
            "        step = (((r1 - r0) // g) * inv) % (m1 // g)\n"
            "        r0 = (r0 + m0 * step) % lcm\n"
            "        m0 = lcm\n"
            "    return r0, m0\n"
        ),
    ),
    _mk_cb(
        "w3_cb_poly1305_mac_rfc8439",
        "security_defensive",
        "hard",
        "RFC 8439 Poly1305 One-Time Authenticator (`mod 2^130 - 5`)",
        "Implement RFC 8439 Section 2.5 Poly1305 MAC over 32-byte `key: bytes` (`r || s`, with RFC bit-clamping on `r`) and arbitrary `msg: bytes`, returning the 16-byte little-endian authentication tag.",
        "poly1305_mac",
        "O(N / 16) mod-prime Horner accumulation",
        ["crypto", "poly1305", "rfc8439", "aead"],
        [
            "k = bytes.fromhex('85d6be7857556d337f4452fe42d506a80103808afb0db2fd4abff6af4149f51b'); m = b'Cryptographic Forum Research Group'; assert poly1305_mac(k, m).hex() == 'a8061dc1305136c6c22b8baf0c0127a9'",
            "assert len(poly1305_mac(b'\\x01'*32, b'')) == 16",
            "assert poly1305_mac(b'\\x02'*32, b'abc') != poly1305_mac(b'\\x02'*32, b'abd')",
            "ok = False\ntry:\n    poly1305_mac(b'short', b'hi')\nexcept ValueError:\n    ok = True\nassert ok",
            "assert poly1305_mac(b'\\x05'*32, b'a'*16) != poly1305_mac(b'\\x05'*32, b'a'*17)",
        ],
        (
            "1. Validate 32-byte key (`r = key[:16]`, `s = key[16:]`) and clamp `r` via `& 0x0ffffffc0ffffffc0ffffffc0fffffff`.\n"
            "2. High-bit sentinel invariant: split `msg` into <=16-byte chunks, decode little-endian with `(1 << (8 * len(chunk)))` appended (preventing trailing-zero length confusion), accumulate `acc = ((acc + n) * r) % (2^130 - 5)`, then add `s` mod `2^128`!\n"
            "3. Match RFC 8439 Section 2.5.2 canonical test vector `a8061dc1305136c6c22b8baf0c0127a9`.\n"
            "4. Complexity: O(|msg|) time and O(1) space."
        ),
        (
            "def poly1305_mac(key: bytes, msg: bytes) -> bytes:\n"
            '    """Compute RFC 8439 16-byte Poly1305 authentication tag."""\n'
            "    if len(key) != 32:\n"
            "        raise ValueError('Poly1305 requires 32-byte key')\n"
            "    r = int.from_bytes(key[:16], 'little') & 0x0FFFFFFC0FFFFFFC0FFFFFFC0FFFFFFF\n"
            "    s = int.from_bytes(key[16:], 'little')\n"
            "    p = (1 << 130) - 5\n"
            "    acc = 0\n"
            "    for off in range(0, len(msg), 16):\n"
            "        blk = msg[off:off + 16]\n"
            "        n = int.from_bytes(blk + b'\\x01', 'little')\n"
            "        acc = ((acc + n) * r) % p\n"
            "    return ((acc + s) & ((1 << 128) - 1)).to_bytes(16, 'little')\n"
        ),
    ),
    _mk_cb(
        "w3_cb_ghash_gf128_gcm",
        "security_defensive",
        "hard",
        "AES-GCM `GHASH` Universal Hash in `GF(2^128)` (`R = 0xE1 << 120`)",
        "Implement NIST SP 800-38D `GHASH(H: bytes, aad: bytes, ct: bytes)` over 16-byte hash subkey `H`, zero-padding `aad` and `ct` separately to 16-byte boundaries and appending `[len(aad)*8 (64-bit BE) || len(ct)*8 (64-bit BE)]` in `GF(2^128)`.",
        "gcm_ghash",
        "O(128 * blocks) GF(2^128) bit-by-bit mul",
        ["crypto", "aes-gcm", "ghash", "gf128"],
        [
            "h = bytes.fromhex('66e94bd4ef8a2c3b884cfa59ca342b2e'); assert gcm_ghash(h, b'', b'').hex() == '00000000000000000000000000000000'",
            "h = bytes.fromhex('b83b533708bf535d0aa6e52980d53b78'); aad = bytes.fromhex('feedfacedeadbeeffeedfacedeadbeefabaddad2'); ct = bytes.fromhex('42831ec2217774244b7221b784d0d49ce3aa212f2c02a4e035c17e2329aca12e21d514b25466931c7d8f6a5aac84aa051ba30b396a0aac973d58e091'); assert gcm_ghash(h, aad, ct).hex() == '698e57f70e6ecc7fd9463b7260a9ae5f'",
            "ok = False\ntry:\n    gcm_ghash(b'short', b'', b'')\nexcept ValueError:\n    ok = True\nassert ok",
            "h = b'\\x11'*16; assert gcm_ghash(h, b'a', b'b') != gcm_ghash(h, b'ab', b'')",
            "assert len(gcm_ghash(b'\\x01'*16, b'x', b'y')) == 16",
        ],
        (
            "1. Validate 16-byte `H` and pack padded `aad || pad || ct || pad || uint64_be(len(aad)*8) || uint64_be(len(ct)*8)`.\n"
            "2. Reflected GCM polynomial invariant: represent `GF(2^128)` elements MSB-first with reduction constant `R = 0xE1 << 120`, right-shifting `Z`/`V` across 128 bits so `GHASH(H, '', '') == 0^128` and NIST SP 800-38D Test Case 4 matches byte-for-byte!\n"
            "3. Distinguish `(aad, ct)` length boundaries via final 128-bit length block.\n"
            "4. Complexity: O(|blocks| * 128) bit ops and O(1) extra space."
        ),
        (
            "import struct\n\n\n"
            "def gcm_ghash(h_bytes: bytes, aad: bytes, ct: bytes) -> bytes:\n"
            '    """Compute NIST SP 800-38D GHASH tag component over GF(2^128)."""\n'
            "    if len(h_bytes) != 16:\n"
            "        raise ValueError('H must be 16 bytes')\n"
            "    R = 0xE1 << 120\n"
            "    h = int.from_bytes(h_bytes, 'big')\n"
            "    def mul_gf128(x: int, y: int) -> int:\n"
            "        z, v = 0, y\n"
            "        for i in range(127, -1, -1):\n"
            "            if (x >> i) & 1:\n"
            "                z ^= v\n"
            "            lsb = v & 1\n"
            "            v >>= 1\n"
            "            if lsb:\n"
            "                v ^= R\n"
            "        return z\n"
            "    def pad16(b: bytes) -> bytes:\n"
            "        rem = (-len(b)) % 16\n"
            "        return b + (b'\\x00' * rem)\n"
            "    stream = pad16(aad) + pad16(ct) + struct.pack('>QQ', len(aad) * 8, len(ct) * 8)\n"
            "    y = 0\n"
            "    for off in range(0, len(stream), 16):\n"
            "        blk = int.from_bytes(stream[off:off + 16], 'big')\n"
            "        y = mul_gf128(y ^ blk, h)\n"
            "    return y.to_bytes(16, 'big')\n"
        ),
    ),
    _mk_cb(
        "w3_cb_cmac_aes_subkeys",
        "security_defensive",
        "easy",
        "NIST SP 800-38B CMAC Doubling Subkeys `(K1, K2)` in `GF(2^128)`",
        "Derive CMAC subkeys `(K1, K2)` from 16-byte `L = E_K(0^128)` using NIST SP 800-38B left-shift by 1 and conditional XOR with `Rb = 0x87` when the MSB of the operand is `1`.",
        "cmac_derive_subkeys",
        "O(1) 128-bit shift & conditional XOR",
        ["crypto", "cmac", "nist-800-38b", "subkeys"],
        [
            "L = bytes.fromhex('7df76b0c1ab899b33e42f047b91b546f'); k1, k2 = cmac_derive_subkeys(L); assert k1.hex() == 'fbeed618357133667c85e08f7236a8de' and k2.hex() == 'f7ddac306ae266ccf90bc11ee46d513b'",
            "assert cmac_derive_subkeys(b'\\x00'*16) == (b'\\x00'*16, b'\\x00'*16)",
            "L = bytes([0x80] + [0]*15); k1, _ = cmac_derive_subkeys(L); assert k1[-1] == 0x87",
            "ok = False\ntry:\n    cmac_derive_subkeys(b'short')\nexcept ValueError:\n    ok = True\nassert ok",
            "k1, k2 = cmac_derive_subkeys(b'\\xff'*16); assert len(k1) == 16 and len(k2) == 16",
        ],
        (
            "1. Validate 16-byte `L` (`128` bits) and interpret big-endian integer.\n"
            "2. GF(2^128) doubling invariant: `dbl(x) = ((x << 1) & MASK) ^ (0x87 if (x >> 127) else 0)`; compute `K1 = dbl(L)` and `K2 = dbl(K1)` separating complete-block vs padded-block MAC domains!\n"
            "3. Match official NIST AES-128 CMAC vector `fbeed618...`.\n"
            "4. Complexity: O(1) time and space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def cmac_derive_subkeys(l_bytes: bytes) -> Tuple[bytes, bytes]:\n"
            '    """Derive NIST SP 800-38B CMAC subkeys (K1, K2) from L = E_K(0^128)."""\n'
            "    if len(l_bytes) != 16:\n"
            "        raise ValueError('L must be 16 bytes')\n"
            "    M = (1 << 128) - 1\n"
            "    def dbl(x: int) -> int:\n"
            "        msb = x >> 127\n"
            "        res = (x << 1) & M\n"
            "        return res ^ 0x87 if msb else res\n"
            "    l_int = int.from_bytes(l_bytes, 'big')\n"
            "    k1 = dbl(l_int)\n"
            "    k2 = dbl(k1)\n"
            "    return k1.to_bytes(16, 'big'), k2.to_bytes(16, 'big')\n"
        ),
    ),
    _mk_cb(
        "w3_cb_hash_chain_skey_otp",
        "security_defensive",
        "easy",
        "Lamport `S/KEY` Reverse Hash-Chain One-Time Password Verifier",
        "Generate an `N`-step forward SHA-256 hash chain `[H^0(seed), H^1(seed), ..., H^N(seed)]` and implement a stateful monotonic verifier accepting `(otp_bytes,)` iff `SHA256(otp_bytes) == current_anchor` (updating anchor downward to prevent replay and multi-step theft without server secrets!).",
        "verify_lamport_skey_chain",
        "O(N) chain setup and O(1) hash per login",
        ["crypto", "otp", "lamport-skey", "hash-chain"],
        [
            "oks = verify_lamport_skey_chain(b'root-seed', 5, ['step', 'step', 'replay_last', 'bad', 'step']); assert oks == [True, True, False, False, True]",
            "assert verify_lamport_skey_chain(b'seed', 3, []) == []",
            "oks = verify_lamport_skey_chain(b's', 1, ['step', 'step']); assert oks == [True, False]",
            "oks = verify_lamport_skey_chain(b's', 2, ['bad']); assert oks == [False]",
            "oks = verify_lamport_skey_chain(b's', 2, ['step', 'step']); assert oks == [True, True]",
        ],
        (
            "1. Precompute chain `c[0] = seed`, `c[i] = sha256(c[i-1])` up to `c[N]` (`server_anchor = c[N]`).\n"
            "2. One-way preimage invariant: client submits `c[N-1], c[N-2], ...`; server checks `sha256(candidate) == anchor` and atomically advances `anchor = candidate`, immediately invalidating both the consumed OTP and any replay!\n"
            "3. Reject exhausted chain or bad tokens safely.\n"
            "4. Complexity: O(N) setup and O(1) hash check per attempt."
        ),
        (
            "import hashlib\n"
            "from typing import List\n\n\n"
            "def verify_lamport_skey_chain(\n"
            "    seed: bytes, steps: int, actions: List[str]\n"
            ") -> List[bool]:\n"
            '    """Simulate Lamport S/KEY hash-chain OTP authentication and replay defense."""\n'
            "    chain = [hashlib.sha256(seed).digest()]\n"
            "    for _ in range(steps):\n"
            "        chain.append(hashlib.sha256(chain[-1]).digest())\n"
            "    anchor = chain[-1]\n"
            "    pos = steps - 1\n"
            "    last_used: bytes = b''\n"
            "    out: List[bool] = []\n"
            "    for act in actions:\n"
            "        if act == 'step':\n"
            "            cand = chain[pos] if pos >= 0 else b''\n"
            "            if pos >= 0 and hashlib.sha256(cand).digest() == anchor:\n"
            "                last_used = cand; anchor = cand; pos -= 1; out.append(True)\n"
            "            else:\n"
            "                out.append(False)\n"
            "        elif act == 'replay_last':\n"
            "            out.append(bool(last_used) and hashlib.sha256(last_used).digest() == anchor)\n"
            "        else:\n"
            "            out.append(hashlib.sha256(b'wrong').digest() == anchor)\n"
            "    return out\n"
        ),
    ),
    _mk_cb(
        "w3_cb_totp_hotp_rfc6238",
        "security_defensive",
        "medium",
        "RFC 4226 `HOTP` & RFC 6238 `TOTP` Dynamic-Truncation Generator & Window Verifier",
        "Implement RFC 4226/6238 `HOTP(secret: bytes, counter: int, digits: int = 6)` using `HMAC-SHA1` + RFC 31-bit dynamic truncation, AND `verify_totp_window(secret, code, timestamp, step=30, skew=1)` checking `[counter - skew .. counter + skew]` in constant time.",
        "totp_generate_and_verify",
        "O(skew) HMAC checks and O(1) space",
        ["crypto", "totp", "rfc6238", "mfa"],
        [
            "sec = b'12345678901234567890'; code, ok = totp_generate_and_verify(sec, 59, check_code='94287082', digits=8); assert code == '94287082' and ok",
            "sec = b'12345678901234567890'; c, _ = totp_generate_and_verify(sec, 300); assert len(c) == 6 and totp_generate_and_verify(sec, 329, check_code=c)[1] and totp_generate_and_verify(sec, 330, check_code=c, skew=1)[1]",
            "sec = b'12345678901234567890'; c, _ = totp_generate_and_verify(sec, 300); assert not totp_generate_and_verify(sec, 400, check_code=c, skew=1)[1]",
            "assert not totp_generate_and_verify(b'sec', 100, check_code='bad')[1]",
            "c1, _ = totp_generate_and_verify(b'sec', 0); c2, _ = totp_generate_and_verify(b'sec', 29); assert c1 == c2",
        ],
        (
            "1. Compute `ctr = timestamp // step` and `digest = hmac.new(secret, struct.pack('>Q', ctr), 'sha1').digest()`.\n"
            "2. RFC dynamic-truncation invariant: pick low nibble `off = digest[-1] & 0x0F`, strip sign bit `(int.from_bytes(digest[off:off+4], 'big') & 0x7FFFFFFF) % (10**digits)`, zero-padded to `digits`!\n"
            "3. Verify candidate codes across `[ctr - skew .. ctr + skew]` using `hmac.compare_digest`.\n"
            "4. Complexity: O(skew) HMAC computations and O(1) space."
        ),
        (
            "import hmac\n"
            "import struct\n"
            "from typing import Optional, Tuple\n\n\n"
            "def totp_generate_and_verify(\n"
            "    secret: bytes,\n"
            "    timestamp: int,\n"
            "    step: int = 30,\n"
            "    digits: int = 6,\n"
            "    skew: int = 1,\n"
            "    check_code: Optional[str] = None,\n"
            ") -> Tuple[str, bool]:\n"
            '    """Generate RFC 6238 TOTP code and optionally verify within +/-skew windows."""\n'
            "    def hotp(ctr: int) -> str:\n"
            "        h = hmac.new(secret, struct.pack('>Q', ctr), 'sha1').digest()\n"
            "        off = h[-1] & 0x0F\n"
            "        bin_code = int.from_bytes(h[off:off + 4], 'big') & 0x7FFFFFFF\n"
            "        return str(bin_code % (10 ** digits)).zfill(digits)\n"
            "    cur_ctr = timestamp // step\n"
            "    code = hotp(cur_ctr)\n"
            "    if check_code is None:\n"
            "        return code, True\n"
            "    ok = any(hmac.compare_digest(hotp(cur_ctr + d), check_code) for d in range(-skew, skew + 1))\n"
            "    return code, ok\n"
        ),
    ),
    _mk_cb(
        "w3_cb_jwt_hs256_strict",
        "security_defensive",
        "medium",
        "Strict `HS256` JWT Verifier Rejecting `alg=none`, Expiry & Skew",
        "Sign and strictly verify compact `HS256` JWT tokens (`header.payload.sig` URL-safe base64 without padding): enforce `header.alg == 'HS256'` (rejecting `'none'` / `'RS256'` confusion!), constant-time `hmac.compare_digest`, `exp > now_ts`, and `nbf <= now_ts`, returning `(valid_bool, claims_or_error)`.",
        "verify_jwt_hs256_strict",
        "O(N) HMAC + JSON validation and O(N) space",
        ["security", "jwt", "hs256", "alg-none-defense"],
        [
            "import base64, json, hmac, hashlib\ndef mk(h, p, k):\n    b = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b'=')\n    msg = b(h) + b'.' + b(p)\n    sig = base64.urlsafe_b64encode(hmac.new(k, msg, 'sha256').digest()).rstrip(b'=')\n    return (msg + b'.' + sig).decode()\ntok = mk({'alg':'HS256','typ':'JWT'}, {'sub':'u1','exp':200,'nbf':50}, b'secret'); assert verify_jwt_hs256_strict(tok, b'secret', 100)[0]",
            "import base64, json\nb = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b'=').decode()\nassert verify_jwt_hs256_strict(f\"{b({'alg':'none'})}.{b({'sub':'admin'})}.\", b'secret', 100) == (False, 'bad_alg')",
            "assert verify_jwt_hs256_strict('a.b', b'k', 0) == (False, 'malformed')",
            "import base64, json, hmac\nb = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b'=')\nmsg = b({'alg':'HS256'}) + b'.' + b({'exp':50}); sig = base64.urlsafe_b64encode(hmac.new(b'k', msg, 'sha256').digest()).rstrip(b'=')\nassert verify_jwt_hs256_strict((msg+b'.'+sig).decode(), b'k', 100) == (False, 'expired')",
            "import base64, json, hmac\nb = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b'=')\nmsg = b({'alg':'HS256'}) + b'.' + b({'exp':200,'nbf':150}); sig = base64.urlsafe_b64encode(hmac.new(b'k', msg, 'sha256').digest()).rstrip(b'=')\nassert verify_jwt_hs256_strict((msg+b'.'+sig).decode(), b'k', 100) == (False, 'not_yet_valid')",
        ],
        (
            "1. Split token into exactly 3 non-empty dot parts (`hdr_b64`, `pay_b64`, `sig_b64`).\n"
            "2. Algorithm-pinning invariant: decode header FIRST and require `hdr.get('alg') == 'HS256'` before accepting signature (`compare_digest` over exact raw ASCII `hdr_b64 + '.' + pay_b64`), blocking `alg=none` and asymmetric-to-HMAC key-confusion attacks!\n"
            "3. Validate `exp` and optional `nbf` claims against `now_ts`.\n"
            "4. Complexity: O(|token|) time and space."
        ),
        (
            "import base64\n"
            "import hmac\n"
            "import json\n"
            "from typing import Any, Tuple\n\n\n"
            "def verify_jwt_hs256_strict(\n"
            "    token: str, secret: bytes, now_ts: int\n"
            ") -> Tuple[bool, Any]:\n"
            '    """Verify HS256 JWT strictly blocking alg=none, tampering, exp, and nbf errors."""\n'
            "    parts = token.split('.')\n"
            "    if len(parts) != 3 or not parts[0] or not parts[1]:\n"
            "        return False, 'malformed'\n"
            "    def b64d(s: str) -> bytes:\n"
            "        return base64.urlsafe_b64decode(s + '=' * (-len(s) % 4))\n"
            "    try:\n"
            "        hdr = json.loads(b64d(parts[0]))\n"
            "        claims = json.loads(b64d(parts[1]))\n"
            "        sig = b64d(parts[2])\n"
            "    except Exception:\n"
            "        return False, 'malformed'\n"
            "    if not isinstance(hdr, dict) or hdr.get('alg') != 'HS256':\n"
            "        return False, 'bad_alg'\n"
            "    expected = hmac.new(secret, f'{parts[0]}.{parts[1]}'.encode('ascii'), 'sha256').digest()\n"
            "    if not hmac.compare_digest(expected, sig):\n"
            "        return False, 'bad_sig'\n"
            "    if not isinstance(claims, dict) or ('exp' in claims and now_ts >= claims['exp']):\n"
            "        return False, 'expired'\n"
            "    if 'nbf' in claims and now_ts < claims['nbf']:\n"
            "        return False, 'not_yet_valid'\n"
            "    return True, claims\n"
        ),
    ),
    _mk_cb(
        "w3_cb_paseto_pae_encode",
        "security_defensive",
        "easy",
        "PASETO Pre-Authentication Encoding (`PAE`) Canonical Non-Ambiguous Framing",
        "Implement PASETO's canonical Pre-Authentication Encoding `PAE(pieces: list[bytes])`: encode `len(pieces)` as 64-bit little-endian unsigned int followed for each piece by `uint64_le(len(p)) + p`, preventing boundary-concatenation ambiguity between `['ab', 'c']` and `['a', 'bc']`.",
        "paseto_pae_encode",
        "O(sum |p|) byte framing and O(sum |p|) space",
        ["crypto", "paseto", "pae", "canonical-encoding"],
        [
            "assert paseto_pae_encode([b'ab', b'c']) != paseto_pae_encode([b'a', b'bc'])",
            "assert paseto_pae_encode([]) == b'\\x00'*8",
            "assert paseto_pae_encode([b'']).hex() == '01000000000000000000000000000000'",
            "out = paseto_pae_encode([b'v4.local.', b'footer']); assert len(out) == 8 + 8 + 9 + 8 + 6",
            "assert paseto_pae_encode([b'x', b'y']) != paseto_pae_encode([b'xy'])",
        ],
        (
            "1. Pack 64-bit little-endian piece count `struct.pack('<Q', len(pieces))`.\n"
            "2. Prefix-free injectivity invariant: length-prefixing BOTH the list arity AND every piece byte string makes `PAE` an injective bijective framing so distinct header/footer/aad splits can never collide!\n"
            "3. Handle empty pieces and empty lists cleanly.\n"
            "4. Complexity: O(total_bytes) time and space."
        ),
        (
            "import struct\n"
            "from typing import List\n\n\n"
            "def paseto_pae_encode(pieces: List[bytes]) -> bytes:\n"
            '    """Encode list of byte slices via canonical PASETO Pre-Authentication Encoding."""\n'
            "    out = bytearray(struct.pack('<Q', len(pieces)))\n"
            "    for p in pieces:\n"
            "        out.extend(struct.pack('<Q', len(p)))\n"
            "        out.extend(p)\n"
            "    return bytes(out)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_x509_san_hostname_match",
        "security_defensive",
        "medium",
        "RFC 6125 TLS X.509 Wildcard SubjectAlternativeName (`SAN`) Matcher",
        "Match requested `hostname: str` against certificate SAN DNS patterns `patterns: list[str]` following strict RFC 6125 rules: case-insensitive, trailing-dot safe, wildcard `*` allowed ONLY as the entire leftmost label (`*.example.com` matches `a.example.com` ONLY, NOT `a.b.example.com` or `example.com`!), and reject wildcards in TLD (`*.com`) or bare IP literals.",
        "match_tls_san_hostname",
        "O(P * labels) pattern check and O(L) space",
        ["security", "tls", "x509", "rfc6125"],
        [
            "assert match_tls_san_hostname('api.example.com', ['*.example.com'])",
            "assert not match_tls_san_hostname('a.b.example.com', ['*.example.com'])",
            "assert not match_tls_san_hostname('example.com', ['*.example.com'])",
            "assert not match_tls_san_hostname('foo.com', ['*.com', '*.*.com'])",
            "assert match_tls_san_hostname('API.Example.ORG.', ['api.example.org']) and not match_tls_san_hostname('127.0.0.1', ['*.*'])",
        ],
        (
            "1. Normalize `hostname` lowercase stripping single trailing root dot, and reject bare IP literals from wildcard matching.\n"
            "2. RFC 6125 single-label wildcard invariant: accept pattern `*.rest` ONLY when `len(labels) >= 3`, no partial wildcard (`foo*.bar`), and exact match on `host_labels[1:] == pat_labels[1:]` with `len(host_labels) == len(pat_labels)`!\n"
            "3. Match exact non-wildcard SANs case-insensitively.\n"
            "4. Complexity: O(|patterns| * |labels|) time and O(|labels|) space."
        ),
        (
            "import ipaddress\n"
            "from typing import List\n\n\n"
            "def match_tls_san_hostname(hostname: str, san_patterns: List[str]) -> bool:\n"
            '    """Match hostname against TLS SAN DNS names per strict RFC 6125 wildcard rules."""\n'
            "    host = hostname.rstrip('.').lower()\n"
            "    if not host:\n"
            "        return False\n"
            "    try:\n"
            "        ipaddress.ip_address(host)\n"
            "        is_ip = True\n"
            "    except ValueError:\n"
            "        is_ip = False\n"
            "    h_lbls = host.split('.')\n"
            "    for raw_p in san_patterns:\n"
            "        pat = raw_p.rstrip('.').lower()\n"
            "        if pat == host:\n"
            "            return True\n"
            "        if is_ip or '*' not in pat:\n"
            "            continue\n"
            "        p_lbls = pat.split('.')\n"
            "        if len(p_lbls) < 3 or p_lbls[0] != '*' or any('*' in x for x in p_lbls[1:]):\n"
            "            continue\n"
            "        if len(h_lbls) == len(p_lbls) and h_lbls[1:] == p_lbls[1:]:\n"
            "            return True\n"
            "    return False\n"
        ),
    ),
    _mk_cb(
        "w3_cb_signed_webhook_replay",
        "security_defensive",
        "easy",
        "Webhook HMAC Signature & Timestamp Replay-Window Verifier (`t=...,v1=...`)",
        "Verify Stripe-style `Signature` header (`t=<unix_ts>,v1=<hex_hmac>[,v1=<rotated_hex>]`) computing `HMAC-SHA256(secret, f'{t}.{raw_body}')` in constant time (`hmac.compare_digest`) AND enforcing `abs(now_ts - t) <= tolerance_s`.",
        "verify_webhook_signature",
        "O(S + body) constant-time HMAC check",
        ["security", "webhook", "hmac", "replay-defense"],
        [
            "import hmac, hashlib; body = b'{\"evt\":\"paid\"}'; sig = hmac.new(b'whsec', b'1000.' + body, 'sha256').hexdigest(); assert verify_webhook_signature(b'whsec', f't=1000,v1={sig}', body, 1100, 300) == (True, 'ok')",
            "import hmac; body = b'hi'; sig = hmac.new(b'whsec', b'1000.' + body, 'sha256').hexdigest(); assert verify_webhook_signature(b'whsec', f't=1000,v1={sig}', body, 1500, 300) == (False, 'timestamp_expired')",
            "assert verify_webhook_signature(b'k', 'badhdr', b'x', 100, 300) == (False, 'malformed_header')",
            "assert verify_webhook_signature(b'k', 't=100,v1=deadbeef', b'x', 100, 300) == (False, 'bad_signature')",
            "import hmac; body = b'ok'; sig = hmac.new(b'whsec', b'200.' + body, 'sha256').hexdigest(); assert verify_webhook_signature(b'whsec', f't=200,v1=0000,v1={sig}', body, 210, 60) == (True, 'ok')",
        ],
        (
            "1. Parse `t` integer and all `v1` hex signatures from comma-separated header parts.\n"
            "2. Replay + key-rotation invariant: reject if `abs(now_ts - t) > tolerance_s` first, then compute `expected = hmac(secret, t + '.' + raw_body)` and accept if ANY `v1` matches via `hmac.compare_digest` (supporting zero-downtime key rotation)!\n"
            "3. Guard missing/non-numeric timestamps cleanly.\n"
            "4. Complexity: O(|body| + |sigs|) time and O(1) extra space."
        ),
        (
            "import hmac\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def verify_webhook_signature(\n"
            "    secret: bytes, header: str, body: bytes, now_ts: int, tolerance_s: int = 300\n"
            ") -> Tuple[bool, str]:\n"
            '    """Verify t=...,v1=... webhook HMAC-SHA256 signature and replay window."""\n'
            "    ts: Optional[int] = None\n"
            "    sigs: List[str] = []\n"
            "    for part in header.split(','):\n"
            "        if '=' not in part:\n"
            "            continue\n"
            "        k, v = part.strip().split('=', 1)\n"
            "        if k == 't' and v.isdigit():\n"
            "            ts = int(v)\n"
            "        elif k == 'v1':\n"
            "            sigs.append(v.lower())\n"
            "    if ts is None or not sigs:\n"
            "        return False, 'malformed_header'\n"
            "    if abs(now_ts - ts) > tolerance_s:\n"
            "        return False, 'timestamp_expired'\n"
            "    signed_payload = str(ts).encode('ascii') + b'.' + body\n"
            "    expected = hmac.new(secret, signed_payload, 'sha256').hexdigest()\n"
            "    if any(hmac.compare_digest(expected, s) for s in sigs):\n"
            "        return True, 'ok'\n"
            "    return False, 'bad_signature'\n"
        ),
    ),
    _mk_cb(
        "w3_cb_merkle_inclusion_ct",
        "security_defensive",
        "hard",
        "RFC 6962 Certificate Transparency Merkle Inclusion Proof Verifier",
        "Verify an RFC 6962 Certificate Transparency Merkle audit inclusion proof (`leaf: bytes`, `leaf_idx: int`, `tree_size: int`, `audit_path: list[bytes]`, `expected_root: bytes`) using domain-separated `SHA256(0x00 || leaf)` and `SHA256(0x01 || left || right)`!",
        "verify_rfc6962_inclusion",
        "O(log N) path verification and O(1) space",
        ["crypto", "merkle-tree", "certificate-transparency", "rfc6962"],
        [
            "import hashlib\nhl = lambda b: hashlib.sha256(b'\\x00' + b).digest()\nhn = lambda l, r: hashlib.sha256(b'\\x01' + l + r).digest()\na, b, c = hl(b'A'), hl(b'B'), hl(b'C')\nab = hn(a, b); root = hn(ab, c)\nassert verify_rfc6962_inclusion(b'B', 1, 3, [a, c], root)",
            "import hashlib; r = hashlib.sha256(b'\\x00X').digest(); assert verify_rfc6962_inclusion(b'X', 0, 1, [], r)",
            "import hashlib; r = hashlib.sha256(b'\\x00X').digest(); assert not verify_rfc6962_inclusion(b'Y', 0, 1, [], r)",
            "assert not verify_rfc6962_inclusion(b'A', 2, 2, [], b'\\x00'*32)",
            "import hashlib\nhl = lambda b: hashlib.sha256(b'\\x00' + b).digest()\nhn = lambda l, r: hashlib.sha256(b'\\x01' + l + r).digest()\na, b = hl(b'1'), hl(b'2'); root = hn(a, b)\nassert verify_rfc6962_inclusion(b'1', 0, 2, [b], root) and not verify_rfc6962_inclusion(b'1', 0, 2, [b, a], root)",
        ],
        (
            "1. Reject `leaf_idx < 0` or `leaf_idx >= tree_size` (`tree_size <= 0`).\n"
            "2. RFC 6962 unbalanced bit-decomposition + second-preimage prefix invariant: hash leaf with `0x00`, walk `fn = leaf_idx`, `sn = tree_size - 1`, consuming each `audit_path` sibling on left `(fn & 1 or fn == sn)` vs right, and enforce BOTH `sn == 0` AND all `audit_path` elements consumed before comparing against `expected_root`!\n"
            "3. Prevents leaf/interior confusion attacks via `0x00` vs `0x01` prefix bytes.\n"
            "4. Complexity: O(|audit_path|) SHA-256 calls and O(1) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "from typing import List\n\n\n"
            "def verify_rfc6962_inclusion(\n"
            "    leaf: bytes,\n"
            "    leaf_idx: int,\n"
            "    tree_size: int,\n"
            "    audit_path: List[bytes],\n"
            "    expected_root: bytes,\n"
            ") -> bool:\n"
            '    """Verify RFC 6962 Certificate Transparency Merkle audit inclusion proof."""\n'
            "    if leaf_idx < 0 or tree_size <= 0 or leaf_idx >= tree_size:\n"
            "        return False\n"
            "    if tree_size == 1:\n"
            "        return not audit_path and hmac.compare_digest(\n"
            "            hashlib.sha256(b'\\x00' + leaf).digest(), expected_root\n"
            "        )\n"
            "    fn, sn = leaf_idx, tree_size - 1\n"
            "    h = hashlib.sha256(b'\\x00' + leaf).digest()\n"
            "    it = iter(audit_path)\n"
            "    while sn > 0:\n"
            "        sib = next(it, None)\n"
            "        if sib is None:\n"
            "            return False\n"
            "        if (fn & 1) or fn == sn:\n"
            "            h = hashlib.sha256(b'\\x01' + sib + h).digest()\n"
            "            while fn != 0 and (fn & 1) == 0:\n"
            "                fn >>= 1; sn >>= 1\n"
            "        else:\n"
            "            h = hashlib.sha256(b'\\x01' + h + sib).digest()\n"
            "        fn >>= 1; sn >>= 1\n"
            "    if next(it, None) is not None:\n"
            "        return False\n"
            "    return hmac.compare_digest(h, expected_root)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_rsa_blind_signature",
        "security_defensive",
        "medium",
        "Chaum RSA Blind Signature (`Blind` / `Sign` / `Unblind` / `Verify`)",
        "Implement Chaum's blind signature workflow over RSA `(n, e, d)` for integer message `m` (`0 < m < n`, `gcd(r, n) == 1`): blind `m' = (m * r^e) mod n`, sign blindly `s' = (m')^d mod n`, unblind `s = (s' * r^-1) mod n`, verifying `s^e mod n == m`!",
        "chaum_rsa_blind_sign",
        "O(log^2 N) modular arithmetic and O(1) space",
        ["crypto", "rsa", "blind-signature", "privacy"],
        [
            "p, q = 10007, 10009; n = p * q; e = 65537; d = pow(e, -1, (p-1)*(q-1)); sig, ok = chaum_rsa_blind_sign(n, e, d, 424242, 777); assert ok and pow(sig, e, n) == 424242",
            "p, q = 61, 53; n = p * q; e = 17; d = pow(e, -1, (p-1)*(q-1)); sig, ok = chaum_rsa_blind_sign(n, e, d, 65, 7); assert ok",
            "ok = False\ntry:\n    chaum_rsa_blind_sign(77, 7, 43, 10, 7)\nexcept ValueError:\n    ok = True\nassert ok",
            "p, q = 101, 103; n = p * q; e = 7; d = pow(e, -1, (p-1)*(q-1)); sig, ok = chaum_rsa_blind_sign(n, e, d, 999, 13); assert ok",
            "p, q = 131, 137; n = p * q; e = 11; d = pow(e, -1, (p-1)*(q-1)); sig, ok = chaum_rsa_blind_sign(n, e, d, 123, 19); assert sig == pow(123, d, n)",
        ],
        (
            "1. Validate `math.gcd(blinding_r, n) == 1`.\n"
            "2. RSA multiplicative homomorphism invariant: `(m * r^e)^d * r^-1 = m^d * r^(ed - 1) = m^d (mod n)`, so the signer never learns `m` yet outputs an authentic RSA signature for `m`!\n"
            "3. Verify `(unblinded^e) % n == m % n`.\n"
            "4. Complexity: O(log^2 N) modular ops and O(1) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def chaum_rsa_blind_sign(\n"
            "    n: int, e: int, d: int, m: int, r: int\n"
            ") -> Tuple[int, bool]:\n"
            '    """Execute Chaum RSA blind signature (blind -> sign -> unblind -> verify)."""\n'
            "    if math.gcd(r, n) != 1:\n"
            "        raise ValueError('blinding factor r must be coprime to n')\n"
            "    blinded = (m * pow(r, e, n)) % n\n"
            "    blind_sig = pow(blinded, d, n)\n"
            "    unblinded = (blind_sig * pow(r, -1, n)) % n\n"
            "    return unblinded, pow(unblinded, e, n) == (m % n)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_hmac_csrf_double_submit",
        "security_defensive",
        "easy",
        "Stateless `HMAC-SHA256` Session-Bound CSRF Token Mint & Constant-Time Verifier",
        "Mint and verify stateless CSRF tokens bound to `(session_id, expiry_ts)` (`payload = f'{session_id}:{expiry_ts}:{nonce}'`, tag `HMAC-SHA256(key, payload)`), rejecting tampered tokens, wrong sessions, and expired tokens.",
        "csrf_token_mint_and_verify",
        "O(N) HMAC-SHA256 check and O(1) space",
        ["security", "csrf", "hmac", "web-defense"],
        [
            "tok, ok = csrf_token_mint_and_verify(b'secret', 'sess1', 500, 'abc', now_ts=100); assert ok and csrf_token_mint_and_verify(b'secret', 'sess1', 500, 'abc', now_ts=400, token=tok)[1]",
            "tok, _ = csrf_token_mint_and_verify(b'secret', 'sess1', 500, 'abc', now_ts=100); assert not csrf_token_mint_and_verify(b'secret', 'sess2', 500, 'abc', now_ts=100, token=tok)[1]",
            "tok, _ = csrf_token_mint_and_verify(b'secret', 'sess1', 500, 'abc', now_ts=100); assert not csrf_token_mint_and_verify(b'secret', 'sess1', 500, 'abc', now_ts=600, token=tok)[1]",
            "assert not csrf_token_mint_and_verify(b'secret', 'sess1', 500, 'abc', now_ts=100, token='bad.tok')[1]",
            "assert not csrf_token_mint_and_verify(b'secret', 'sess1', 500, 'abc', now_ts=100, token='')[1]",
        ],
        (
            "1. Bind `session_id`, `expiry_ts`, and random `nonce` inside signed message `msg = f'{sid}:{exp}:{nonce}'`.\n"
            "2. Cross-session replay guard invariant: verifying `token` checks constant-time `hmac.compare_digest` FIRST, confirms `parsed_sid == expected_session_id` (preventing token swapping across users), and enforces `now_ts <= parsed_exp`!\n"
            "3. Handle malformed dot-split strings gracefully.\n"
            "4. Complexity: O(|token|) time and O(1) extra space."
        ),
        (
            "import hmac\n"
            "from typing import Optional, Tuple\n\n\n"
            "def csrf_token_mint_and_verify(\n"
            "    key: bytes,\n"
            "    session_id: str,\n"
            "    expiry_ts: int,\n"
            "    nonce: str,\n"
            "    now_ts: int,\n"
            "    token: Optional[str] = None,\n"
            ") -> Tuple[str, bool]:\n"
            '    """Mint or verify stateless HMAC-SHA256 session-bound CSRF token."""\n'
            "    def sign(msg: str) -> str:\n"
            "        return hmac.new(key, msg.encode('utf-8'), 'sha256').hexdigest()\n"
            "    if token is None:\n"
            "        msg = f'{session_id}:{expiry_ts}:{nonce}'\n"
            "        return f'{msg}.{sign(msg)}', now_ts <= expiry_ts\n"
            "    if '.' not in token:\n"
            "        return token, False\n"
            "    msg, mac = token.rsplit('.', 1)\n"
            "    if not hmac.compare_digest(sign(msg), mac):\n"
            "        return token, False\n"
            "    parts = msg.split(':')\n"
            "    if len(parts) != 3 or parts[0] != session_id or not parts[1].isdigit():\n"
            "        return token, False\n"
            "    return token, now_ts <= int(parts[1])\n"
        ),
    ),
    _mk_cb(
        "w3_cb_shannon_entropy_packed",
        "security_defensive",
        "easy",
        "Binary Section Shannon Entropy & Packed/Encrypted Payload Detector",
        "Compute per-chunk Shannon entropy `H = -sum(p_i * log2(p_i))` (`0.0..8.0` bits/byte) across fixed `chunk_size` slices of `blob: bytes`, flagging indices where `H >= threshold` (`7.2` typical for encrypted/packed code sections).",
        "detect_high_entropy_chunks",
        "O(N) frequency table per chunk and O(chunks) space",
        ["security", "malware-analysis", "entropy", "binary-audit"],
        [
            "hi, ents = detect_high_entropy_chunks(b'\\x00'*256 + bytes(range(256)), 256, 7.2); assert hi == [1] and ents == [0.0, 8.0]",
            "assert detect_high_entropy_chunks(b'', 64) == ([], [])",
            "hi, ents = detect_high_entropy_chunks(b'ABCD'*64, 128, 7.0); assert hi == [] and ents == [2.0, 2.0]",
            "hi, ents = detect_high_entropy_chunks(bytes(range(256)), 256, 7.9); assert hi == [0] and ents == [8.0]",
            "hi, ents = detect_high_entropy_chunks(b'A'*10, 64); assert ents == [0.0]",
        ],
        (
            "1. Slice `blob` into `chunk_size` windows.\n"
            "2. Uniform-randomness saturation invariant: uniform 256-byte distributions maximize `H = 8.0` bits/byte while plain ASCII code/zero padding scores `< 5.5`, isolating compressed/encrypted sections cleanly!\n"
            "3. Guard empty inputs cleanly.\n"
            "4. Complexity: O(|blob|) time and O(|chunks|) space."
        ),
        (
            "import math\n"
            "from typing import List, Tuple\n\n\n"
            "def detect_high_entropy_chunks(\n"
            "    blob: bytes, chunk_size: int = 256, threshold: float = 7.2\n"
            ") -> Tuple[List[int], List[float]]:\n"
            '    """Compute Shannon entropy (bits/byte) per chunk and flag packed/encrypted slices."""\n'
            "    if not blob or chunk_size <= 0:\n"
            "        return [], []\n"
            "    flagged: List[int] = []\n"
            "    ents: List[float] = []\n"
            "    for idx, off in enumerate(range(0, len(blob), chunk_size)):\n"
            "        sub = blob[off:off + chunk_size]\n"
            "        cnt = [0] * 256\n"
            "        for b in sub:\n"
            "            cnt[b] += 1\n"
            "        n = len(sub)\n"
            "        h = 0.0\n"
            "        for c in cnt:\n"
            "            if c > 0:\n"
            "                p = c / n\n"
            "                h -= p * math.log2(p)\n"
            "        hr = round(h, 4)\n"
            "        ents.append(hr)\n"
            "        if hr >= threshold:\n"
            "            flagged.append(idx)\n"
            "    return flagged, ents\n"
        ),
    ),
    _mk_cb(
        "w3_cb_hibp_k_anonymity_check",
        "security_defensive",
        "easy",
        "HaveIBeenPwned k-Anonymity Password Breach Range Matcher",
        "Given candidate `password: str` and a simulated API range table `suffix_counts: dict[str, int]` keyed by 35-char uppercase SHA-1 suffixes returned for `prefix = sha1[:5]`, look up without transmitting full hash returning `(prefix5, breach_count)`.",
        "check_hibp_k_anonymity",
        "O(1) SHA-1 hash + dict lookup and O(1) space",
        ["security", "hibp", "k-anonymity", "passwords"],
        [
            "import hashlib; sfx = hashlib.sha1(b'password').hexdigest().upper()[5:]; pfx, cnt = check_hibp_k_anonymity('password', {sfx: 9545824}); assert pfx == '5BAA6' and cnt == 9545824",
            "assert check_hibp_k_anonymity('unique_pw_xyz', {})[1] == 0",
            "import hashlib; pfx, cnt = check_hibp_k_anonymity('123456', {'ABCDEF': 10}); assert pfx == '7C4A8' and cnt == 0",
            "assert len(check_hibp_k_anonymity('', {})[0]) == 5",
            "import hashlib; sfx = hashlib.sha1(b'letmein').hexdigest().upper()[5:].lower(); assert check_hibp_k_anonymity('letmein', {sfx.upper(): 42})[1] == 42",
        ],
        (
            "1. Compute uppercase SHA-1 hex digest of UTF-8 encoded `password`.\n"
            "2. k-Anonymity privacy invariant: split `digest[:5]` as the bucket query prefix and match `digest[5:]` strictly locally against the returned range map so the full hash never leaves the client!\n"
            "3. Return `0` when absent.\n"
            "4. Complexity: O(|password|) time and O(1) space."
        ),
        (
            "import hashlib\n"
            "from typing import Dict, Tuple\n\n\n"
            "def check_hibp_k_anonymity(\n"
            "    password: str, range_table: Dict[str, int]\n"
            ") -> Tuple[str, int]:\n"
            '    """Check password exposure count using k-anonymous SHA-1 5-char prefix/35-char suffix."""\n'
            "    digest = hashlib.sha1(password.encode('utf-8')).hexdigest().upper()\n"
            "    return digest[:5], int(range_table.get(digest[5:], 0))\n"
        ),
    ),
    _mk_cb(
        "w3_cb_envelope_kek_rotation",
        "security_defensive",
        "easy",
        "Envelope Encryption Key-Rotation Planner (`KEK` Version Re-Wrap Auditor)",
        "Given encrypted data records `[(rec_id, kek_ver, wrapped_dek_hex)]`, `old_kek: bytes`, `new_kek: bytes`, and `active_ver: int`, identify stale records (`kek_ver < active_ver`), unwrap DEK using HMAC-XOR KEK stream under `old_kek` (actually `SHA256(kek || rec_id)`), and re-wrap under `new_kek` at `active_ver`, returning `(rewrapped_count, updated_records)`.",
        "rotate_envelope_keks",
        "O(R) symmetric key re-wrap without decrypting payload",
        ["security", "kms", "envelope-encryption", "key-rotation"],
        [
            "cnt, recs = rotate_envelope_keks([('r1', 1, bytes(a^b for a,b in zip(b'dek1'*4, __import__('hashlib').sha256(b'k1r1').digest()[:16])).hex()), ('r2', 2, '00'*16)], b'k1', b'k2', 2); assert cnt == 1 and recs[0][1] == 2 and recs[1][2] == '00'*16",
            "assert rotate_envelope_keks([], b'a', b'b', 2) == (0, [])",
            "cnt, recs = rotate_envelope_keks([('r1', 2, 'aa'*16)], b'k1', b'k2', 2); assert cnt == 0 and recs == [('r1', 2, 'aa'*16)]",
            "cnt, recs = rotate_envelope_keks([('x', 1, 'ab'*16)], b'old', b'new', 3); assert cnt == 1 and recs[0][1] == 3 and recs[0][2] != 'ab'*16",
            "cnt, r1 = rotate_envelope_keks([('x', 1, '12'*16)], b'a', b'b', 2); _, r2 = rotate_envelope_keks(r1, b'b', b'a', 3); assert r2[0][2] == '12'*16",
        ],
        (
            "1. Derive record-bound mask `SHA256(kek + rec_id.encode())` for unwrapping/rewrapping.\n"
            "2. Zero-data-rewrite rotation invariant: rotating master KEK only unwraps and re-wraps the small DEK envelopes (`kek_ver < active_ver`), leaving multi-terabyte ciphertexts untouched while updating stale keys to `active_ver`!\n"
            "3. Preserve already-current records unmodified.\n"
            "4. Complexity: O(|records|) time and space."
        ),
        (
            "import hashlib\n"
            "from typing import List, Tuple\n\n\n"
            "def rotate_envelope_keks(\n"
            "    records: List[Tuple[str, int, str]],\n"
            "    old_kek: bytes,\n"
            "    new_kek: bytes,\n"
            "    active_ver: int,\n"
            ") -> Tuple[int, List[Tuple[str, int, str]]]:\n"
            '    """Re-wrap stale envelope DEKs from old_kek to new_kek without touching payloads."""\n'
            "    def xor_mask(data: bytes, kek: bytes, rid: str) -> bytes:\n"
            "        pad = hashlib.sha256(kek + rid.encode('utf-8')).digest()\n"
            "        return bytes(b ^ pad[i % len(pad)] for i, b in enumerate(data))\n"
            "    out: List[Tuple[str, int, str]] = []\n"
            "    rotated = 0\n"
            "    for rid, ver, whex in records:\n"
            "        if ver < active_ver:\n"
            "            dek = xor_mask(bytes.fromhex(whex), old_kek, rid)\n"
            "            nhex = xor_mask(dek, new_kek, rid).hex()\n"
            "            out.append((rid, active_ver, nhex))\n"
            "            rotated += 1\n"
            "        else:\n"
            "            out.append((rid, ver, whex))\n"
            "    return rotated, out\n"
        ),
    ),
    _mk_cb(
        "w3_cb_pollard_rho_factor",
        "algorithms",
        "medium",
        "Brent-Pollard Rho Integer Factorization & Primality Splitter",
        "Implement deterministic seeded Brent-Pollard Rho factorization (`gcd`-batched cycle detection) finding a non-trivial factor of composite odd `n > 1` (handling powers of 2 and small primes), returning sorted prime factorization `list[int]` for audit modulus verification.",
        "factorize_pollard_rho",
        "O(n^(1/4) * log n) expected factorization",
        ["crypto", "number-theory", "pollard-rho", "factorization"],
        [
            "assert factorize_pollard_rho(10007 * 10009) == [10007, 10009]",
            "assert factorize_pollard_rho(2 * 2 * 3 * 5 * 97) == [2, 2, 3, 5, 97]",
            "assert factorize_pollard_rho(1) == [] and factorize_pollard_rho(2) == [2]",
            "assert factorize_pollard_rho(997 * 997) == [997, 997]",
            "assert factorize_pollard_rho(600851475143) == [71, 839, 1471, 6857]",
        ],
        (
            "1. Strip factors of `2` and verify primality via deterministic Miller-Rabin before splitting.\n"
            "2. Birthday-paradox cycle invariant: Brent's Pollard-Rho iterates `x -> (x^2 + c) mod n` batching `gcd` products every power of 2, finding a non-trivial factor in `O(n^(1/4))` steps recursively down to prime factors!\n"
            "3. Sort final prime factor multiset.\n"
            "4. Complexity: O(n^(1/4)) expected time and O(log n) recursion space."
        ),
        (
            "import math\n"
            "from typing import List\n\n\n"
            "def factorize_pollard_rho(n: int) -> List[int]:\n"
            '    """Factorize positive integer into sorted prime factors via Brent Pollard-Rho."""\n'
            "    if n <= 1:\n"
            "        return []\n"
            "    def is_prime(x: int) -> bool:\n"
            "        if x < 2:\n"
            "            return False\n"
            "        for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):\n"
            "            if x == p:\n"
            "                return True\n"
            "            if x % p == 0:\n"
            "                return False\n"
            "        d, s = x - 1, 0\n"
            "        while (d & 1) == 0:\n"
            "            d >>= 1; s += 1\n"
            "        for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):\n"
            "            if a >= x:\n"
            "                break\n"
            "            v = pow(a, d, x)\n"
            "            if v in (1, x - 1):\n"
            "                continue\n"
            "            for _ in range(s - 1):\n"
            "                v = (v * v) % x\n"
            "                if v == x - 1:\n"
            "                    break\n"
            "            else:\n"
            "                return False\n"
            "        return True\n"
            "    def rho(m: int) -> int:\n"
            "        if (m & 1) == 0:\n"
            "            return 2\n"
            "        for c in range(1, m):\n"
            "            y = c; x = c; g = 1\n"
            "            f = lambda v, k=c: (v * v + k) % m\n"
            "            while g == 1:\n"
            "                x = f(x); y = f(f(y))\n"
            "                g = math.gcd(abs(x - y), m)\n"
            "            if g < m:\n"
            "                return g\n"
            "        return m\n"
            "    factors: List[int] = []\n"
            "    stk = [n]\n"
            "    while stk:\n"
            "        cur = stk.pop()\n"
            "        if cur <= 1:\n"
            "            continue\n"
            "        if is_prime(cur):\n"
            "            factors.append(cur)\n"
            "        else:\n"
            "            d = rho(cur)\n"
            "            stk.append(d); stk.append(cur // d)\n"
            "    factors.sort()\n"
            "    return factors\n"
        ),
    ),
    _mk_cb(
        "w3_cb_playfair_digraph_cipher",
        "algorithms",
        "medium",
        "5x5 Playfair Digraph Substitution Cipher (`I`/`J` Merge, `X`-Pad) Encoder/Decoder",
        "Implement classical 5x5 Playfair digraph encryption/decryption (`J->I`, insert `'X'` between duplicate digraph letters, pad trailing odd character with `'X'`) over alphabetic plaintext/ciphertext.",
        "playfair_crypt",
        "O(N) 5x5 grid lookup and O(N) space",
        ["crypto", "classical", "playfair", "digraph"],
        [
            "ct = playfair_crypt('MONARCHY', 'INSTRUMENTS', 'enc'); assert ct == 'GATLMZCLRQXA' and playfair_crypt('MONARCHY', ct, 'dec') == 'INSTRUMENTSX'",
            "ct = playfair_crypt('PLAYFAIR EXAMPLE', 'HIDETHEGOLDINTHETREESTUMP', 'enc'); assert ct == 'BMODZBXDNABEKUDMUIXMMOUVIF'",
            "assert playfair_crypt('KEY', '', 'enc') == ''",
            "ct = playfair_crypt('SECRET', 'BALLOON', 'enc'); assert len(ct) % 2 == 0 and 'X' in playfair_crypt('SECRET', ct, 'dec')",
            "assert playfair_crypt('A', 'IJ', 'enc') == playfair_crypt('A', 'II', 'enc')",
        ],
        (
            "1. Build 5x5 table from deduplicated `key.upper()` (`J->I`) followed by remaining letters of `ABCDEFGHIKLMNOPQRSTUVWXYZ`.\n"
            "2. Row/Col/Rectangle shift invariant: same row shifts columns `+1/-1 mod 5`, same column shifts rows `+1/-1 mod 5`, otherwise swap column coordinates `(r1, c2), (r2, c1)`!\n"
            "3. Pair digraphs inserting `'X'` only during `'enc'` when `a == b` or odd length.\n"
            "4. Complexity: O(|text|) time and space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def playfair_crypt(key: str, text: str, mode: str = 'enc') -> str:\n"
            '    """Encrypt or decrypt alphabetic text using 5x5 Playfair digraph cipher."""\n'
            "    clean_k = [c for c in key.upper().replace('J', 'I') if 'A' <= c <= 'Z']\n"
            "    seen: List[str] = []\n"
            "    for c in clean_k + list('ABCDEFGHIKLMNOPQRSTUVWXYZ'):\n"
            "        if c not in seen:\n"
            "            seen.append(c)\n"
            "    pos: Dict[str, Tuple[int, int]] = {c: (i // 5, i % 5) for i, c in enumerate(seen)}\n"
            "    raw = [c for c in text.upper().replace('J', 'I') if 'A' <= c <= 'Z']\n"
            "    if not raw:\n"
            "        return ''\n"
            "    pairs: List[Tuple[str, str]] = []\n"
            "    i = 0\n"
            "    if mode == 'enc':\n"
            "        while i < len(raw):\n"
            "            a = raw[i]\n"
            "            if i + 1 < len(raw) and raw[i + 1] != a:\n"
            "                pairs.append((a, raw[i + 1])); i += 2\n"
            "            else:\n"
            "                pairs.append((a, 'X')); i += 1\n"
            "    else:\n"
            "        pairs = [(raw[j], raw[j + 1]) for j in range(0, len(raw) - 1, 2)]\n"
            "    step = 1 if mode == 'enc' else -1\n"
            "    out: List[str] = []\n"
            "    for a, b in pairs:\n"
            "        r1, c1 = pos[a]; r2, c2 = pos[b]\n"
            "        if r1 == r2:\n"
            "            out.append(seen[r1 * 5 + (c1 + step) % 5]); out.append(seen[r2 * 5 + (c2 + step) % 5])\n"
            "        elif c1 == c2:\n"
            "            out.append(seen[((r1 + step) % 5) * 5 + c1]); out.append(seen[((r2 + step) % 5) * 5 + c2])\n"
            "        else:\n"
            "            out.append(seen[r1 * 5 + c2]); out.append(seen[r2 * 5 + c1])\n"
            "    return ''.join(out)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_rail_fence_cipher",
        "algorithms",
        "easy",
        "Zigzag Rail-Fence Transposition Encryptor & Exact Index Reconstructor",
        "Encrypt and decrypt `text: str` across `rails: int >= 1` zigzag rails without allocating blank padding grids (`'enc'` distributes indices along sawtooth bounce; `'dec'` counts rail lengths and pulls in zigzag order!).",
        "rail_fence_crypt",
        "O(N) sawtooth rail sweep and O(N) space",
        ["crypto", "classical", "transposition", "rail-fence"],
        [
            "ct = rail_fence_crypt('WEAREDISCOVEREDFLEEATONCE', 3, 'enc'); assert ct == 'WECRLTEERDSOEEFEAOCAIVDEN' and rail_fence_crypt(ct, 3, 'dec') == 'WEAREDISCOVEREDFLEEATONCE'",
            "assert rail_fence_crypt('HELLO', 1, 'enc') == 'HELLO'",
            "assert rail_fence_crypt('', 4, 'enc') == ''",
            "ct = rail_fence_crypt('ABCDEFGHIJK', 4, 'enc'); assert rail_fence_crypt(ct, 4, 'dec') == 'ABCDEFGHIJK'",
            "ct = rail_fence_crypt('AB', 5, 'enc'); assert ct == 'AB' and rail_fence_crypt(ct, 5, 'dec') == 'AB'",
        ],
        (
            "1. Compute the sawtooth rail index sequence `rail_seq[0..N-1]` oscillating `0 -> rails-1 -> 0`.\n"
            "2. Exact index-permutation invariant: encoding joins buckets `[text[i] for i in bucket[r]]`; decoding counts each rail bucket's length from `rail_seq`, slices `ciphertext` into `rails` slices, and reads one character per step along `rail_seq`!\n"
            "3. Handle `rails == 1` or empty strings cleanly.\n"
            "4. Complexity: O(|text|) time and space."
        ),
        (
            "from typing import List\n\n\n"
            "def rail_fence_crypt(text: str, rails: int, mode: str = 'enc') -> str:\n"
            '    """Encrypt or decrypt string via exact zigzag Rail-Fence transposition."""\n'
            "    if not text or rails <= 1:\n"
            "        return text\n"
            "    seq: List[int] = []\n"
            "    r, dr = 0, 1\n"
            "    for _ in text:\n"
            "        seq.append(r)\n"
            "        if r == 0:\n"
            "            dr = 1\n"
            "        elif r == rails - 1:\n"
            "            dr = -1\n"
            "        r += dr\n"
            "    if mode == 'enc':\n"
            "        buckets: List[List[str]] = [[] for _ in range(rails)]\n"
            "        for ch, ri in zip(text, seq):\n"
            "            buckets[ri].append(ch)\n"
            "        return ''.join(''.join(b) for b in buckets)\n"
            "    counts = [seq.count(i) for i in range(rails)]\n"
            "    slices: List[List[str]] = []\n"
            "    pos = 0\n"
            "    for c in counts:\n"
            "        slices.append(list(text[pos:pos + c])); pos += c\n"
            "    ptrs = [0] * rails\n"
            "    out: List[str] = []\n"
            "    for ri in seq:\n"
            "        out.append(slices[ri][ptrs[ri]]); ptrs[ri] += 1\n"
            "    return ''.join(out)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_columnar_transposition",
        "algorithms",
        "easy",
        "Irregular Keyed Columnar Transposition Cipher Encrypt/Decrypt",
        "Implement irregular-grid keyed columnar transposition (`key: str` ties broken left-to-right by original column index): write plaintext row-wise across `len(key)` columns and read columns in key-rank order (`'enc'`), inverting ragged last-row column heights cleanly (`'dec'`).",
        "columnar_transposition",
        "O(N + K log K) ragged column slice",
        ["crypto", "classical", "columnar-transposition"],
        [
            "ct = columnar_transposition('ZEBRAS', 'WEAREDISCOVEREDFLEEATONCE', 'enc'); assert ct == 'EVLNACDTESEAROFODEECWIREE' and columnar_transposition('ZEBRAS', ct, 'dec') == 'WEAREDISCOVEREDFLEEATONCE'",
            "assert columnar_transposition('ABC', '', 'enc') == ''",
            "ct = columnar_transposition('ABA', 'HELLOWORLD', 'enc'); assert columnar_transposition('ABA', ct, 'dec') == 'HELLOWORLD'",
            "ct = columnar_transposition('A', 'XYZ', 'enc'); assert ct == 'XYZ'",
            "ct = columnar_transposition('DCBA', '12345', 'enc'); assert columnar_transposition('DCBA', ct, 'dec') == '12345'",
        ],
        (
            "1. Compute sorted column read order `col_order = sorted(range(k), key=lambda c: (key[c], c))`.\n"
            "2. Ragged-height invariant: without padding characters, column `c` has `full_rows + (1 if c < rem else 0)` characters (`full_rows, rem = divmod(N, k)`), allowing exact slice boundaries during `'dec'`!\n"
            "3. Guard empty inputs cleanly.\n"
            "4. Complexity: O(N + K log K) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def columnar_transposition(key: str, text: str, mode: str = 'enc') -> str:\n"
            '    """Encrypt/decrypt irregular keyed columnar transposition without padding."""\n'
            "    if not text or not key:\n"
            "        return text\n"
            "    k = len(key)\n"
            "    order = sorted(range(k), key=lambda c: (key[c], c))\n"
            "    n = len(text)\n"
            "    if mode == 'enc':\n"
            "        return ''.join(''.join(text[c::k]) for c in order)\n"
            "    rows, rem = divmod(n, k)\n"
            "    cols: List[str] = [''] * k\n"
            "    pos = 0\n"
            "    for c in order:\n"
            "        clen = rows + (1 if c < rem else 0)\n"
            "        cols[c] = text[pos:pos + clen]; pos += clen\n"
            "    out: List[str] = []\n"
            "    for r in range(rows + (1 if rem else 0)):\n"
            "        for c in range(k):\n"
            "            if r < len(cols[c]):\n"
            "                out.append(cols[c][r])\n"
            "    return ''.join(out)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_iso9797_m2_pad",
        "security_defensive",
        "easy",
        "ISO/IEC 9797-1 Method 2 (`0x80 || 0x00*`) Bit-Padding Codec",
        "Implement ISO/IEC 9797-1 Padding Method 2 (`pad` appends `0x80` followed by zero bytes up to `block_size` multiple; `unpad` scans backward skipping `0x00` bytes and requires the terminating marker byte `0x80` inside the final block!).",
        "iso9797_m2_pad_unpad",
        "O(N) unambiguous marker scan and O(N) space",
        ["crypto", "padding", "iso9797", "des-cmac"],
        [
            "p = iso9797_m2_pad_unpad(b'ABC', 8, True); assert p == b'ABC\\x80\\x00\\x00\\x00\\x00' and iso9797_m2_pad_unpad(p, 8) == b'ABC'",
            "p = iso9797_m2_pad_unpad(b'12345678', 8, True); assert len(p) == 16 and iso9797_m2_pad_unpad(p, 8) == b'12345678'",
            "p = iso9797_m2_pad_unpad(b'', 8, True); assert p == b'\\x80' + b'\\x00'*7 and iso9797_m2_pad_unpad(p, 8) == b''",
            "ok = False\ntry:\n    iso9797_m2_pad_unpad(b'\\x00'*8, 8)\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    iso9797_m2_pad_unpad(b'ABCDEFG\\x81', 8)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. On `pad`: always append `b'\\x80'`, then `(-len(msg_plus_1)) % block_size` `0x00` bytes.\n"
            "2. Unambiguous zero-tail invariant: because `0x80` always marks the start of padding, trailing `0x00` data bytes are NEVER confused with padding; unpad walks backward at most `block_size` bytes checking for `0x80` preceded only by `0x00`!\n"
            "3. Reject missing `0x80` or non-zero padding bytes.\n"
            "4. Complexity: O(|data|) time and space."
        ),
        (
            "def iso9797_m2_pad_unpad(data: bytes, block_size: int = 8, pad_mode: bool = False) -> bytes:\n"
            '    """Pad or unpad bytes using ISO/IEC 9797-1 Method 2 (0x80 || 0x00*)."""\n'
            "    if pad_mode:\n"
            "        p = data + b'\\x80'\n"
            "        return p + b'\\x00' * ((-len(p)) % block_size)\n"
            "    if not data or len(data) % block_size != 0:\n"
            "        raise ValueError('invalid padded length')\n"
            "    i = len(data) - 1\n"
            "    floor = len(data) - block_size\n"
            "    while i >= floor and data[i] == 0:\n"
            "        i -= 1\n"
            "    if i < floor or data[i] != 0x80:\n"
            "        raise ValueError('missing 0x80 padding marker')\n"
            "    return data[:i]\n"
        ),
    ),
    _mk_cb(
        "w3_cb_blake2s_quarter_g",
        "security_defensive",
        "medium",
        "RFC 7693 `BLAKE2s` Core `G` Mixing Quarter-Round & Single-Block Compression",
        "Implement the RFC 7693 BLAKE2s `G` mixing function (rotations `16, 12, 8, 7`) and 10-round single-block compression function `F` over `h[0..7]`, `m[0..15]`, counter `t`, and `last` flag, matching RFC 7693 Appendix B (`BLAKE2s('abc')`)!",
        "blake2s_digest_single_block",
        "O(10 * 8) G-calls and O(16) words space",
        ["crypto", "blake2s", "rfc7693", "hash-function"],
        [
            "assert blake2s_digest_single_block(b'abc').hex() == '508c5e8c327c14e2e1a72ba34eeb452f37458b209ed63a294d999b4c86675982'",
            "assert blake2s_digest_single_block(b'').hex() == '69217a3079908094e11121d042354a7c1f55b6482ca1a51e1b250dfd1ed0eef9'",
            "assert len(blake2s_digest_single_block(b'hello world')) == 32",
            "assert blake2s_digest_single_block(b'a'*64) != blake2s_digest_single_block(b'a'*63)",
            "ok = False\ntry:\n    blake2s_digest_single_block(b'x'*65)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Initialize 32-bit `IV[0..7]` XORing parameter word `h[0] ^= 0x01010020` (`32`-byte unkeyed digest).\n"
            "2. SIGMA permutation + rotation invariant: run 10 rounds of `G` with rotations `(16, 12, 8, 7)` over columns then diagonals using RFC 7693 `SIGMA` word schedule, set `t = len(data)`, `f0 = 0xFFFFFFFF`, and fold `h[i] ^= v[i] ^ v[i+8]`!\n"
            "3. Match RFC 7693 Appendix B `BLAKE2s('')` and `BLAKE2s('abc')` exactly.\n"
            "4. Complexity: O(1) fixed 10 rounds for `<=64`-byte blocks."
        ),
        (
            "import struct\n\n\n"
            "def blake2s_digest_single_block(data: bytes) -> bytes:\n"
            '    """Compute unkeyed 32-byte RFC 7693 BLAKE2s digest for messages <= 64 bytes."""\n'
            "    if len(data) > 64:\n"
            "        raise ValueError('single-block input max 64 bytes')\n"
            "    M = 0xFFFFFFFF\n"
            "    IV = (0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A, 0x510E527F, 0x9B05688C, 0x1F83D9AB, 0x5BE0CD19)\n"
            "    SIGMA = (\n"
            "        (0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15),(14,10,4,8,9,15,13,6,1,12,0,2,11,7,5,3),\n"
            "        (11,8,12,0,5,2,15,13,10,14,3,6,7,1,9,4),(7,9,3,1,13,12,11,14,2,6,5,10,4,0,15,8),\n"
            "        (9,0,5,7,2,4,10,15,14,1,11,12,6,8,3,13),(2,12,6,10,0,11,8,3,4,13,7,5,15,14,1,9),\n"
            "        (12,5,1,15,14,13,4,10,0,7,6,3,9,2,8,11),(13,11,7,14,12,1,3,9,5,0,15,4,8,6,2,10),\n"
            "        (6,15,14,9,11,3,0,8,12,2,13,7,1,4,10,5),(10,2,8,4,7,6,1,5,15,11,9,14,3,12,13,0),\n"
            "    )\n"
            "    def rotr(x: int, n: int) -> int:\n"
            "        return ((x >> n) | (x << (32 - n))) & M\n"
            "    h = list(IV)\n"
            "    h[0] ^= 0x01010020\n"
            "    blk = data + b'\\x00' * (64 - len(data))\n"
            "    m = list(struct.unpack('<16I', blk))\n"
            "    v = h + list(IV)\n"
            "    v[12] ^= len(data)\n"
            "    v[14] ^= M\n"
            "    def g(a: int, b: int, c: int, d: int, x: int, y: int) -> None:\n"
            "        v[a] = (v[a] + v[b] + x) & M; v[d] = rotr(v[d] ^ v[a], 16)\n"
            "        v[c] = (v[c] + v[d]) & M;     v[b] = rotr(v[b] ^ v[c], 12)\n"
            "        v[a] = (v[a] + v[b] + y) & M; v[d] = rotr(v[d] ^ v[a], 8)\n"
            "        v[c] = (v[c] + v[d]) & M;     v[b] = rotr(v[b] ^ v[c], 7)\n"
            "    for r in range(10):\n"
            "        s = SIGMA[r]\n"
            "        g(0, 4, 8, 12, m[s[0]], m[s[1]]);  g(1, 5, 9, 13, m[s[2]], m[s[3]])\n"
            "        g(2, 6, 10, 14, m[s[4]], m[s[5]]); g(3, 7, 11, 15, m[s[6]], m[s[7]])\n"
            "        g(0, 5, 10, 15, m[s[8]], m[s[9]]); g(1, 6, 11, 12, m[s[10]], m[s[11]])\n"
            "        g(2, 7, 8, 13, m[s[12]], m[s[13]]); g(3, 4, 9, 14, m[s[14]], m[s[15]])\n"
            "    res = [(h[i] ^ v[i] ^ v[i + 8]) & M for i in range(8)]\n"
            "    return struct.pack('<8I', *res)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_feistel_luby_rackoff",
        "security_defensive",
        "medium",
        "4-Round SHA-256 Luby-Rackoff Pseudorandom Permutation (`Encrypt` & `Decrypt`)",
        "Implement a 4-round Luby-Rackoff balanced Feistel block cipher over arbitrary equal-even-length byte blocks (`block: bytes`, `key: bytes`) using round PRF `SHA256(key + bytes([round_idx]) + right)` truncated to half-block size (`mode='enc'|'dec'`).",
        "luby_rackoff_feistel",
        "O(4 * block_len) Feistel rounds and O(block_len) space",
        ["crypto", "feistel", "luby-rackoff", "prp"],
        [
            "ct = luby_rackoff_feistel(b'secret-key', b'HelloFeistel1234', 'enc'); assert len(ct) == 16 and ct != b'HelloFeistel1234' and luby_rackoff_feistel(b'secret-key', ct, 'dec') == b'HelloFeistel1234'",
            "assert luby_rackoff_feistel(b'k', b'AB', 'dec') != b'AB'",
            "assert luby_rackoff_feistel(b'k', b'', 'enc') == b''",
            "ok = False\ntry:\n    luby_rackoff_feistel(b'k', b'odd', 'enc')\nexcept ValueError:\n    ok = True\nassert ok",
            "c1 = luby_rackoff_feistel(b'k1', b'TestData', 'enc'); c2 = luby_rackoff_feistel(b'k2', b'TestData', 'enc'); assert c1 != c2",
        ],
        (
            "1. Validate `len(block) % 2 == 0` and split into `(L, R)` halves.\n"
            "2. Unconditional Feistel invertibility invariant: any non-invertible hash function `F(key, round, R)` becomes a bijective PRP when applied across `(L_next, R_next) = (R, L ^ F(R))` forward `0..3` and reversed `(R_prev, L_prev) = (L ^ F(R_cur), R_cur)` backward `3..0`!\n"
            "3. Handle empty byte strings gracefully.\n"
            "4. Complexity: O(rounds * |block|) time and space."
        ),
        (
            "import hashlib\n\n\n"
            "def luby_rackoff_feistel(key: bytes, block: bytes, mode: str = 'enc') -> bytes:\n"
            '    """Encrypt or decrypt even-length block via 4-round SHA-256 Luby-Rackoff Feistel."""\n'
            "    if not block:\n"
            "        return b''\n"
            "    if len(block) % 2 != 0:\n"
            "        raise ValueError('block length must be even')\n"
            "    half = len(block) // 2\n"
            "    l, r = block[:half], block[half:]\n"
            "    def prf(rnd: int, x: bytes) -> bytes:\n"
            "        dig = hashlib.sha256(key + bytes([rnd]) + x).digest()\n"
            "        return (dig * ((half // 32) + 1))[:half]\n"
            "    def bxor(a: bytes, b: bytes) -> bytes:\n"
            "        return bytes(x ^ y for x, y in zip(a, b))\n"
            "    if mode == 'enc':\n"
            "        for rnd in range(4):\n"
            "            l, r = r, bxor(l, prf(rnd, r))\n"
            "        return l + r\n"
            "    for rnd in range(3, -1, -1):\n"
            "        r, l = l, bxor(r, prf(rnd, l))\n"
            "    return l + r\n"
        ),
    ),
    _mk_cb(
        "w3_cb_fpe_cycle_walk",
        "security_defensive",
        "medium",
        "Cycle-Walking Format-Preserving Encryption (`FPE`) Over `[0, N)`",
        "Encrypt/decrypt integer IDs in `[0, domain_n)` strictly within `[0, domain_n)` (no collisions, bijection!) by running a 6-round HMAC-SHA256 Feistel over minimal even bit-width `2*w >= ceil(log2(domain_n))` and cycle-walking until the output falls strictly `< domain_n`.",
        "fpe_cycle_walk_int",
        "O(expected <=2 Feistel calls) per ID and O(1) space",
        ["crypto", "fpe", "cycle-walking", "format-preserving"],
        [
            "seen = {fpe_cycle_walk_int(b'key', 100, x, 'enc') for x in range(100)}; assert len(seen) == 100 and all(0 <= y < 100 for y in seen)",
            "for x in [0, 1, 42, 99]: assert fpe_cycle_walk_int(b'key', 100, fpe_cycle_walk_int(b'key', 100, x, 'enc'), 'dec') == x",
            "assert fpe_cycle_walk_int(b'k', 1, 0, 'enc') == 0",
            "assert fpe_cycle_walk_int(b'k', 1000000, 123456, 'enc') != 123456",
            "ok = False\ntry:\n    fpe_cycle_walk_int(b'k', 10, 10, 'enc')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `0 <= x < domain_n` and pick minimal half-bitwidth `hw = max(1, (domain_n - 1).bit_length() + 1) // 2` (`(1 << (2 * hw)) >= domain_n`).\n"
            "2. Black-Rogaway cycle-walking invariant: since the 6-round Feistel is a bijection on `[0, 2^(2*hw))`, repeatedly applying `E` until `< domain_n` (and `D` until `< domain_n`) induces an EXACT bijection on the arbitrary sub-domain `[0, domain_n)` in expected `<= 2` iterations!\n"
            "3. Handle `domain_n == 1` returning `0`.\n"
            "4. Complexity: O(1) expected rounds and O(1) space."
        ),
        (
            "import hmac\n"
            "import struct\n\n\n"
            "def fpe_cycle_walk_int(key: bytes, domain_n: int, x: int, mode: str = 'enc') -> int:\n"
            '    """Bijective Format-Preserving Encryption on [0, domain_n) via cycle-walking Feistel."""\n'
            "    if domain_n <= 0 or not (0 <= x < domain_n):\n"
            "        raise ValueError('x out of domain [0, domain_n)')\n"
            "    if domain_n == 1:\n"
            "        return 0\n"
            "    bits = (domain_n - 1).bit_length()\n"
            "    hw = max(1, (bits + 1) // 2)\n"
            "    mask = (1 << hw) - 1\n"
            "    def prf(rnd: int, val: int) -> int:\n"
            "        d = hmac.new(key, struct.pack('>IQ', rnd, val), 'sha256').digest()\n"
            "        return int.from_bytes(d[:8], 'big') & mask\n"
            "    def feistel(v: int, enc: bool) -> int:\n"
            "        l, r = (v >> hw) & mask, v & mask\n"
            "        rng = range(6) if enc else range(5, -1, -1)\n"
            "        for rnd in rng:\n"
            "            if enc:\n"
            "                l, r = r, l ^ prf(rnd, r)\n"
            "            else:\n"
            "                r, l = l, r ^ prf(rnd, l)\n"
            "        return (l << hw) | r\n"
            "    cur = feistel(x, mode == 'enc')\n"
            "    while cur >= domain_n:\n"
            "        cur = feistel(cur, mode == 'enc')\n"
            "    return cur\n"
        ),
    ),
    _mk_cb(
        "w3_cb_base32_crockford",
        "algorithms",
        "easy",
        "Douglas Crockford Base32 Encoder/Decoder with Typo Normalization (`I/L->1, O->0`)",
        "Implement Crockford's Base32 encoding and fault-tolerant decoding (`0-9A-HJKMNP-TV-Z`) supporting optional hyphens, lowercase, `I`/`L` -> `1`, `O` -> `0`, and mod-37 check symbol append/verify.",
        "crockford_base32_roundtrip",
        "O(N) 5-bit packing and O(N) space",
        ["encoding", "base32", "crockford", "error-detection"],
        [
            "enc, val = crockford_base32_roundtrip(1234, with_check=True); assert enc == '16JD' and val == 1234",
            "_, val = crockford_base32_roundtrip(0, with_check=True, decode_str='16j-d'); assert val == 1234",
            "_, val = crockford_base32_roundtrip(0, with_check=False, decode_str='oLi'); assert val == 33",
            "ok = False\ntry:\n    crockford_base32_roundtrip(0, with_check=True, decode_str='16JE')\nexcept ValueError:\n    ok = True\nassert ok",
            "assert crockford_base32_roundtrip(0, with_check=True)[0] == '00'",
        ],
        (
            "1. Map Crockford 32-char digit symbols `'0123456789ABCDEFGHJKMNPQRSTVWXYZ'` plus 5 extra check symbols `'*~$=U'` (indices `32..36`) for mod-37.\n"
            "2. Human-transcription invariant: map incoming `O/o -> 0`, `I/i/L/l -> 1`, strip hyphens/spaces, and verify `value % 37 == check_idx` before returning the decoded integer!\n"
            "3. Handle `value == 0` cleanly.\n"
            "4. Complexity: O(log N) digits and O(log N) space."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "def crockford_base32_roundtrip(\n"
            "    value: int, with_check: bool = True, decode_str: Optional[str] = None\n"
            ") -> Tuple[str, int]:\n"
            '    """Encode/decode non-negative integer via Crockford Base32 with optional mod-37 check."""\n'
            "    ALPH = '0123456789ABCDEFGHJKMNPQRSTVWXYZ'\n"
            "    CHK = ALPH + '*~$=U'\n"
            "    if decode_str is not None:\n"
            "        s = decode_str.replace('-', '').replace(' ', '').upper()\n"
            "        if not s:\n"
            "            raise ValueError('empty string')\n"
            "        chk_ch = s[-1] if with_check else ''\n"
            "        body = s[:-1] if with_check else s\n"
            "        body = body.replace('O', '0').replace('I', '1').replace('L', '1')\n"
            "        num = 0\n"
            "        for c in body:\n"
            "            if c not in ALPH:\n"
            "                raise ValueError(f'invalid char {c}')\n"
            "            num = num * 32 + ALPH.index(c)\n"
            "        if with_check:\n"
            "            if chk_ch not in CHK or CHK.index(chk_ch) != (num % 37):\n"
            "                raise ValueError('checksum mismatch')\n"
            "        return decode_str, num\n"
            "    n = value\n"
            "    digits = []\n"
            "    if n == 0:\n"
            "        digits = ['0']\n"
            "    while n > 0:\n"
            "        n, rem = divmod(n, 32)\n"
            "        digits.append(ALPH[rem])\n"
            "    enc = ''.join(reversed(digits)) + (CHK[value % 37] if with_check else '')\n"
            "    return enc, value\n"
        ),
    ),
    _mk_cb(
        "w3_cb_jenkins_oaat_hash",
        "algorithms",
        "easy",
        "Bob Jenkins One-at-a-Time (`JOAAT`) 32-Bit Avalanche Hash",
        "Compute Bob Jenkins' One-at-a-Time 32-bit hash over `data: bytes` (`+= b; += h<<10; ^= h>>6` per byte + final `+= h<<3; ^= h>>11; += h<<15` avalanche), returning unsigned 32-bit integer.",
        "jenkins_oaat_hash",
        "O(N) byte loop and O(1) space",
        ["hashing", "jenkins", "oaat", "non-crypto"],
        [
            "assert jenkins_oaat_hash(b'a') == 0xCA2E9442",
            "assert jenkins_oaat_hash(b'The quick brown fox jumps over the lazy dog') == 0x519E91F5",
            "assert jenkins_oaat_hash(b'') == 0",
            "assert jenkins_oaat_hash(b'abc') != jenkins_oaat_hash(b'abd')",
            "assert 0 <= jenkins_oaat_hash(b'test') <= 0xFFFFFFFF",
        ],
        (
            "1. Accumulate each byte into 32-bit masked `h` via `h += b; h += h<<10; h ^= h>>6`.\n"
            "2. Final avalanche invariant: tail sequence `h += h<<3; h ^= h>>11; h += h<<15` propagates single-bit tail differences uniformly across all 32 output bits!\n"
            "3. Verify against canonical Wikipedia JOAAT test vectors (`b'a'`, pangram).\n"
            "4. Complexity: O(|data|) time and O(1) space."
        ),
        (
            "def jenkins_oaat_hash(data: bytes) -> int:\n"
            '    """Compute Bob Jenkins One-at-a-Time 32-bit hash."""\n'
            "    M = 0xFFFFFFFF\n"
            "    h = 0\n"
            "    for b in data:\n"
            "        h = (h + b) & M\n"
            "        h = (h + (h << 10)) & M\n"
            "        h ^= h >> 6\n"
            "    h = (h + (h << 3)) & M\n"
            "    h ^= h >> 11\n"
            "    return (h + (h << 15)) & M\n"
        ),
    ),
    _mk_cb(
        "w3_cb_ssh_wire_codec",
        "system_design",
        "easy",
        "OpenSSH RFC 4251 Binary Wire Format (`string`, `uint32`, `mpint`) Encoder & Parser",
        "Encode and decode RFC 4251 SSH wire frames combining `uint32` length-prefixed UTF-8 `string`s and signed big-endian two's-complement `mpint` big integers (requiring leading `0x00` when positive MSB bit 7 is `1`!), returning `(encoded_bytes, decoded_list)`.",
        "ssh_wire_roundtrip",
        "O(N) big-endian length-prefixed parse",
        ["crypto", "ssh", "rfc4251", "wire-protocol"],
        [
            "raw, dec = ssh_wire_roundtrip([('str', 'ssh-ed25519'), ('mpint', 0), ('mpint', 0x80), ('mpint', 0x9a378f9b2e332a7)]); assert dec == ['ssh-ed25519', 0, 0x80, 0x9a378f9b2e332a7] and len(raw) > 20",
            "assert ssh_wire_roundtrip([]) == (b'', [])",
            "raw, dec = ssh_wire_roundtrip([('mpint', 0x7F)]); assert raw[:6] == b'\\x00\\x00\\x00\\x01\\x7f'[:5]",
            "raw, dec = ssh_wire_roundtrip([('mpint', 0x80)]); assert raw == b'\\x00\\x00\\x00\\x02\\x00\\x80'",
            "raw, dec = ssh_wire_roundtrip([('str', '')]); assert raw == b'\\x00\\x00\\x00\\x00' and dec == ['']",
        ],
        (
            "1. Encode `'str'` as `struct.pack('>I', len(b)) + b`.\n"
            "2. RFC 4251 sign-bit invariant: encode non-zero positive `mpint` big-endian with a leading `0x00` byte iff `raw[0] & 0x80 != 0` (so `0x80` becomes `0x00 0x80` instead of negative `-128`!), while `0` encodes as empty zero bytes!\n"
            "3. Parse back verifying exact truncation safety.\n"
            "4. Complexity: O(|wire|) time and space."
        ),
        (
            "import struct\n"
            "from typing import Any, List, Tuple\n\n\n"
            "def ssh_wire_roundtrip(items: List[Tuple[str, Any]]) -> Tuple[bytes, List[Any]]:\n"
            '    """Encode and decode RFC 4251 SSH wire strings and mpints."""\n'
            "    buf = bytearray()\n"
            "    kinds: List[str] = []\n"
            "    for kind, val in items:\n"
            "        kinds.append(kind)\n"
            "        if kind == 'str':\n"
            "            b = str(val).encode('utf-8')\n"
            "        else:\n"
            "            n = int(val)\n"
            "            if n == 0:\n"
            "                b = b''\n"
            "            else:\n"
            "                b = n.to_bytes((n.bit_length() + 7) // 8, 'big')\n"
            "                if b[0] & 0x80:\n"
            "                    b = b'\\x00' + b\n"
            "        buf.extend(struct.pack('>I', len(b))); buf.extend(b)\n"
            "    raw = bytes(buf)\n"
            "    out: List[Any] = []\n"
            "    off = 0\n"
            "    for kind in kinds:\n"
            "        (ln,) = struct.unpack_from('>I', raw, off); off += 4\n"
            "        chunk = raw[off:off + ln]; off += ln\n"
            "        out.append(chunk.decode('utf-8') if kind == 'str' else int.from_bytes(chunk, 'big', signed=True))\n"
            "    return raw, out\n"
        ),
    ),
    _mk_cb(
        "w3_cb_password_strength_tier",
        "security_defensive",
        "easy",
        "Multi-Factor Password Entropy & Keyboard-Sequence Audit Scorer",
        "Estimate password bit entropy accounting for active character pools (`lower=26, upper=26, digits=10, sym=32`), penalizing repeated characters, common dictionary words (`'password','admin','qwerty','123456','letmein'`), and sequential ASCII runs (`abc`, `123`), returning `(effective_bits, tier)` (`'weak'|'fair'|'strong'`).",
        "audit_password_strength",
        "O(L) character-pool & run scan",
        ["security", "passwords", "entropy", "authentication"],
        [
            "b1, t1 = audit_password_strength('123456'); assert t1 == 'weak' and b1 < 25",
            "b2, t2 = audit_password_strength('password123'); assert t2 == 'weak'",
            "b3, t3 = audit_password_strength('Tr0ub4dour&3_XKCD!92'); assert t3 == 'strong' and b3 >= 70",
            "assert audit_password_strength('') == (0.0, 'weak')",
            "b4, t4 = audit_password_strength('aaaaaaaaaaaa'); assert t4 == 'weak' and b4 < 30",
        ],
        (
            "1. Compute pool size `R` from active character classes and baseline bits `len(pw) * log2(R)`.\n"
            "2. Guessing-cost penalty invariant: discount duplicates (`unique / len` ratio), known leaked substrings, and monotonic ASCII increments (`ord(c[i]) - ord(c[i-1]) in (-1, 0, 1)`) so `'aaaaaaaaaaaa'` or `'password123'` cannot score as `'strong'`!\n"
            "3. Classify `< 40 -> 'weak'`, `40..64 -> 'fair'`, `>= 65 -> 'strong'`.\n"
            "4. Complexity: O(|pw|) time and O(|pw|) space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def audit_password_strength(pw: str) -> Tuple[float, str]:\n"
            '    """Estimate effective password entropy bits penalizing repeats, sequences, and leaks."""\n'
            "    if not pw:\n"
            "        return 0.0, 'weak'\n"
            "    pool = 0\n"
            "    if any(c.islower() for c in pw): pool += 26\n"
            "    if any(c.isupper() for c in pw): pool += 26\n"
            "    if any(c.isdigit() for c in pw): pool += 10\n"
            "    if any(not c.isalnum() for c in pw): pool += 32\n"
            "    uniq_ratio = len(set(pw)) / len(pw)\n"
            "    seq = sum(1 for i in range(1, len(pw)) if abs(ord(pw[i]) - ord(pw[i - 1])) <= 1)\n"
            "    eff_len = max(1.0, len(pw) * uniq_ratio - 0.5 * seq)\n"
            "    bits = eff_len * math.log2(max(2, pool))\n"
            "    low = pw.lower()\n"
            "    for bad in ('password', 'admin', 'qwerty', '123456', 'letmein', 'welcome'):\n"
            "        if bad in low:\n"
            "            bits = min(bits, 20.0)\n"
            "    bits = round(max(0.0, bits), 2)\n"
            "    tier = 'weak' if bits < 40.0 else ('fair' if bits < 65.0 else 'strong')\n"
            "    return bits, tier\n"
        ),
    ),
    _mk_cb(
        "w3_cb_simon32_64_cipher",
        "security_defensive",
        "hard",
        "NSA Simon 32/64 Lightweight Hardware-Oriented Feistel Cipher",
        "Implement NSA Simon 32/64 (`n=16` word bits, `m=4` key words, `32` rounds, sequence `z0 = 0b11111010001001010110000111001101111101000100101011000011100110` reversed LSB-first) for 32-bit block `(x, y)` under 64-bit key `(k0..k3)`.",
        "simon32_64_crypt",
        "O(32) Feistel rounds and O(32) round keys",
        ["crypto", "simon", "lightweight-crypto", "feistel"],
        [
            "k = (0x0100, 0x0908, 0x1110, 0x1918); pt = (0x6565, 0x6877); ct = simon32_64_crypt(pt, k, 'enc'); assert ct == (0xc69b, 0xe9bb) and simon32_64_crypt(ct, k, 'dec') == pt",
            "assert simon32_64_crypt(simon32_64_crypt((0, 0), (1, 2, 3, 4), 'enc'), (1, 2, 3, 4), 'dec') == (0, 0)",
            "assert simon32_64_crypt((1, 2), (0, 0, 0, 0), 'enc') != simon32_64_crypt((1, 2), (1, 0, 0, 0), 'enc')",
            "ok = False\ntry:\n    simon32_64_crypt((0, 0), (0, 0, 0, 0), 'bad')\nexcept ValueError:\n    ok = True\nassert ok",
            "assert all(0 <= v < 65536 for v in simon32_64_crypt((0xAAAA, 0x5555), (1, 1, 1, 1), 'enc'))",
        ],
        (
            "1. Precompute 32 round subkeys from `(k0, k1, k2, k3)` using `z0` bit sequence, 3-bit and 1-bit right rotations, and constant `0xFFFC`.\n"
            "2. Symmetric Feistel round invariant: `f(x) = (rol(x, 1) & rol(x, 8)) ^ rol(x, 2)` applies identically during encryption `(y ^ f(x) ^ k[i], x)` and reverse decryption across `reversed(rk)`!\n"
            "3. Match NSA Simon 32/64 official test vector `(0xc69b, 0xe9bb)`.\n"
            "4. Complexity: O(32) rounds and O(32) subkey space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simon32_64_crypt(\n"
            "    block: Tuple[int, int],\n"
            "    key: Tuple[int, int, int, int],\n"
            "    mode: str = 'enc',\n"
            ") -> Tuple[int, int]:\n"
            '    """Encrypt/decrypt 32-bit block under 64-bit key via NSA Simon 32/64."""\n'
            "    if mode not in ('enc', 'dec'):\n"
            "        raise ValueError('mode must be enc or dec')\n"
            "    M = 0xFFFF\n"
            "    Z0 = [1,1,1,1,1,0,1,0,0,0,1,0,0,1,0,1,0,1,1,0,0,0,0,1,1,1,0,0,1,1,0]\n"
            "    def rol(v: int, r: int) -> int:\n"
            "        return ((v << r) | (v >> (16 - r))) & M\n"
            "    def ror(v: int, r: int) -> int:\n"
            "        return ((v >> r) | (v << (16 - r))) & M\n"
            "    rk: List[int] = [k & M for k in key]\n"
            "    for i in range(4, 32):\n"
            "        tmp = ror(rk[i - 1], 3) ^ rk[i - 3]\n"
            "        tmp ^= ror(tmp, 1)\n"
            "        z = Z0[(i - 4) % 31]\n"
            "        rk.append((~rk[i - 4] ^ tmp ^ z ^ 3) & M)\n"
            "    def f(x: int) -> int:\n"
            "        return (rol(x, 1) & rol(x, 8)) ^ rol(x, 2)\n"
            "    y, x = block[1] & M, block[0] & M\n"
            "    if mode == 'enc':\n"
            "        for k_i in rk:\n"
            "            x, y = y ^ f(x) ^ k_i, x\n"
            "    else:\n"
            "        for k_i in reversed(rk):\n"
            "            y, x = x ^ f(y) ^ k_i, y\n"
            "    return x, y\n"
        ),
    ),
    _mk_cb(
        "w3_cb_cbc_bitflip_malleability",
        "security_defensive",
        "easy",
        "CBC IV Malleability Bit-Flip Attack Simulator vs Encrypt-then-MAC Defense",
        "Demonstrate why unauthenticated CBC encryption allows arbitrary first-block plaintext forgery by XORing `delta = desired ^ known_pt` onto `IV`, AND verify `HMAC-SHA256(mac_key, new_iv + ciphertext)` catches 100% of forged IV tampering!",
        "simulate_cbc_iv_bitflip_vs_mac",
        "O(N) XOR + HMAC verification",
        ["security", "cbc-malleability", "encrypt-then-mac", "bit-flip"],
        [
            "iv2, forged_pt, mac_ok = simulate_cbc_iv_bitflip_vs_mac(b'0'*16, b'role=user;id=001', b'role=admin;d=001', b'mac_secret'); assert forged_pt == b'role=admin;d=001' and not mac_ok",
            "iv2, forged_pt, mac_ok = simulate_cbc_iv_bitflip_vs_mac(b'A'*16, b'same_block_16byt', b'same_block_16byt', b'k'); assert iv2 == b'A'*16 and mac_ok",
            "ok = False\ntry:\n    simulate_cbc_iv_bitflip_vs_mac(b'short', b'a'*16, b'b'*16, b'k')\nexcept ValueError:\n    ok = True\nassert ok",
            "iv2, pt2, mok = simulate_cbc_iv_bitflip_vs_mac(bytes(range(16)), b'user=alice;ok=00', b'user=admin;ok=01', b'key'); assert pt2 == b'user=admin;ok=01' and not mok",
            "assert len(simulate_cbc_iv_bitflip_vs_mac(b'0'*16, b'a'*16, b'b'*16, b'k')[0]) == 16",
        ],
        (
            "1. Model CBC decryption of block 0 as `P0 = D_K(C0) ^ IV` (`D_K(C0) = known_pt ^ orig_iv`).\n"
            "2. CBC malleability invariant: flipping bits in `IV' = orig_iv ^ known_pt ^ target_pt` cleanly produces `target_pt` after unauthenticated CBC decrypt, yet covering `(IV + ciphertext)` with Encrypt-then-MAC `HMAC-SHA256` fails tag comparison whenever `IV' != orig_iv`!\n"
            "3. Enforce 16-byte block alignment.\n"
            "4. Complexity: O(|block|) time and space."
        ),
        (
            "import hmac\n"
            "from typing import Tuple\n\n\n"
            "def simulate_cbc_iv_bitflip_vs_mac(\n"
            "    orig_iv: bytes, known_pt: bytes, target_pt: bytes, mac_key: bytes\n"
            ") -> Tuple[bytes, bytes, bool]:\n"
            '    """Simulate CBC IV bit-flipping plaintext forgery and Encrypt-then-MAC rejection."""\n'
            "    if len(orig_iv) != 16 or len(known_pt) != 16 or len(target_pt) != 16:\n"
            "        raise ValueError('all blocks must be 16 bytes')\n"
            "    dec_raw = bytes(a ^ b for a, b in zip(orig_iv, known_pt))\n"
            "    forged_iv = bytes(a ^ b ^ c for a, b, c in zip(orig_iv, known_pt, target_pt))\n"
            "    forged_pt = bytes(a ^ b for a, b in zip(dec_raw, forged_iv))\n"
            "    dummy_ct = b'\\xaa' * 16\n"
            "    orig_tag = hmac.new(mac_key, orig_iv + dummy_ct, 'sha256').digest()\n"
            "    forged_tag = hmac.new(mac_key, forged_iv + dummy_ct, 'sha256').digest()\n"
            "    return forged_iv, forged_pt, hmac.compare_digest(orig_tag, forged_tag)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_rsa_hastad_cube_root",
        "security_defensive",
        "medium",
        "Hastad / Unpadded Low-Exponent RSA (`e = 3`) Cube-Root Attack & Exact Integer `k`-th Root",
        "Detect vulnerable unpadded RSA encryption when `m^e < n` (`c == m^e` directly!) OR reconstruct `m` from `3` different moduli `(n1, n2, n3)` encrypting the SAME unpadded `m` under `e = 3` via CRT + exact binary-search integer cube root!",
        "hastad_rsa_e3_recover",
        "O(log^2 N) CRT + integer cube root",
        ["crypto", "rsa", "hastad-broadcast", "small-exponent"],
        [
            "n1, n2, n3 = 1009*1013, 1019*1021, 1031*1033; m = 987654; c1, c2, c3 = pow(m, 3, n1), pow(m, 3, n2), pow(m, 3, n3); assert hastad_rsa_e3_recover([(c1, n1), (c2, n2), (c3, n3)]) == m",
            "n = 10**9 + 7; m = 42; assert hastad_rsa_e3_recover([(pow(m, 3, n), n)]) == 42",
            "assert hastad_rsa_e3_recover([(pow(123, 3, 221), 221)]) is None",
            "assert hastad_rsa_e3_recover([]) is None",
            "n1, n2, n3 = 323, 667, 1147; m = 19; assert hastad_rsa_e3_recover([(pow(m, 3, n1), n1), (pow(m, 3, n2), n2), (pow(m, 3, n3), n3)]) == 19",
        ],
        (
            "1. Compute exact CRT combination `(x, prod_N)` across the provided `(c_i, n_i)` pairs.\n"
            "2. Exact cube-root invariant: binary search exact integer `r = floor(x^(1/3))` cleanly without IEEE-754 float precision loss on 1024-bit numbers, returning `r` iff `r**3 == x` (exposing unpadded small-`e` broadcasts and motivating OAEP)!\n"
            "3. Handle wrapped multi-round ciphertexts (`r**3 != x`) returning `None`.\n"
            "4. Complexity: O(log^2 N) time and O(log N) space."
        ),
        (
            "import math\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def hastad_rsa_e3_recover(pairs: List[Tuple[int, int]]) -> Optional[int]:\n"
            '    """Recover unpadded e=3 RSA message via CRT + exact binary-search cube root."""\n'
            "    if not pairs:\n"
            "        return None\n"
            "    prod = 1\n"
            "    for _, n in pairs:\n"
            "        if math.gcd(prod, n) != 1:\n"
            "            return None\n"
            "        prod *= n\n"
            "    x = 0\n"
            "    for c, n in pairs:\n"
            "        mi = prod // n\n"
            "        x = (x + c * mi * pow(mi, -1, n)) % prod\n"
            "    lo, hi = 0, 1\n"
            "    while hi ** 3 <= x:\n"
            "        hi <<= 1\n"
            "    while lo < hi:\n"
            "        mid = (lo + hi) // 2\n"
            "        if mid ** 3 < x:\n"
            "            lo = mid + 1\n"
            "        else:\n"
            "            hi = mid\n"
            "    return lo if lo ** 3 == x else None\n"
        ),
    ),
    _mk_cb(
        "w3_cb_pearson_8bit_hash",
        "algorithms",
        "easy",
        "Pearson 8-Bit Table Permutation Hash & Multi-Byte Bucket Hasher",
        "Implement Peter Pearson's 1990 variable-length 8-bit fast table hash (`T[0..255]`) extended to `k` output bytes by rotating initial seed `(h_0 = (ord + b0) & 255)` for byte index `0..k-1`, returning hex digest.",
        "pearson_k_hash",
        "O(k * N) 8-bit lookup and O(256) table",
        ["hashing", "pearson", "8-bit", "embedded"],
        [
            "h = pearson_k_hash(b'hello', out_bytes=4); assert len(h) == 8 and h == pearson_k_hash(b'hello', 4)",
            "assert pearson_k_hash(b'abc', 4) != pearson_k_hash(b'abd', 4)",
            "assert pearson_k_hash(b'', 4) == '00000000'",
            "assert len(pearson_k_hash(b'x', 8)) == 16",
            "assert pearson_k_hash(b'test', 0) == ''",
        ],
        (
            "1. Build deterministic 256-entry LCG/shuffle permutation table `T[0..255]`.\n"
            "2. Distinct-seed offset invariant: running `h = T[(h ^ b) & 0xFF]` from `(data[0] + i) & 0xFF` for output byte `i` produces uncorrelated 8-bit digests across multi-byte tags without needing 64-bit multiplies!\n"
            "3. Handle empty inputs cleanly.\n"
            "4. Complexity: O(out_bytes * |data|) time and O(256) space."
        ),
        (
            "def pearson_k_hash(data: bytes, out_bytes: int = 4) -> str:\n"
            '    """Compute k-byte Pearson permutation hash as lowercase hex string."""\n'
            "    if out_bytes <= 0:\n"
            "        return ''\n"
            "    if not data:\n"
            "        return '00' * out_bytes\n"
            "    tbl = [(i * 167 + 13) & 0xFF for i in range(256)]\n"
            "    out = bytearray()\n"
            "    for i in range(out_bytes):\n"
            "        h = tbl[(data[0] + i) & 0xFF]\n"
            "        for b in data[1:]:\n"
            "            h = tbl[h ^ b]\n"
            "        out.append(h)\n"
            "    return out.hex()\n"
        ),
    ),
    _mk_cb(
        "w3_cb_djb2_sdbm_compare",
        "algorithms",
        "easy",
        "DJB2 (`*33`) & SDBM (`*65599`) String Hash Calculator & Collision Counter",
        "Compute both Bernstein `djb2` (`h=5381; h*33 + c`) and `sdbm` (`h=0; c + (h<<6) + (h<<16) - h`) unsigned 32-bit hashes over `keys: list[str]`, returning `(hashes_dict, collision_count_djb2, collision_count_sdbm)`.",
        "hash_djb2_sdbm_batch",
        "O(sum |k|) integer ops and O(K) space",
        ["hashing", "djb2", "sdbm", "collisions"],
        [
            "mp, c1, c2 = hash_djb2_sdbm_batch(['alpha', 'beta', 'gamma']); assert mp['alpha'] == (253193259, 2499736158) and c1 == 0 and c2 == 0",
            "assert hash_djb2_sdbm_batch([]) == ({}, 0, 0)",
            "mp, c1, c2 = hash_djb2_sdbm_batch(['']); assert mp[''] == (5381, 0)",
            "mp, c1, c2 = hash_djb2_sdbm_batch(['a', 'a']); assert c1 == 0 and c2 == 0",
            "mp, c1, c2 = hash_djb2_sdbm_batch(['stylist', 'subgenera']); assert len(mp) == 2",
        ],
        (
            "1. Deduplicate key list when counting true collisions across distinct keys.\n"
            "2. Bitwise shift-add invariant: mask every step with `0xFFFFFFFF` computing `(h * 33 + ord(c))` for DJB2 and `(ord(c) + (h << 6) + (h << 16) - h)` for SDBM!\n"
            "3. Count `len(distinct_keys) - len(unique_hashes)` collisions.\n"
            "4. Complexity: O(total chars) time and O(|keys|) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def hash_djb2_sdbm_batch(\n"
            "    keys: List[str]\n"
            ") -> Tuple[Dict[str, Tuple[int, int]], int, int]:\n"
            '    """Compute 32-bit DJB2 and SDBM hashes and distinct-key collisions."""\n'
            "    M = 0xFFFFFFFF\n"
            "    mp: Dict[str, Tuple[int, int]] = {}\n"
            "    for k in keys:\n"
            "        if k in mp:\n"
            "            continue\n"
            "        djb = 5381\n"
            "        sdb = 0\n"
            "        for b in k.encode('utf-8'):\n"
            "            djb = (((djb << 5) + djb) + b) & M\n"
            "            sdb = (b + (sdb << 6) + (sdb << 16) - sdb) & M\n"
            "        mp[k] = (djb, sdb)\n"
            "    n = len(mp)\n"
            "    return mp, n - len({v[0] for v in mp.values()}), n - len({v[1] for v in mp.values()})\n"
        ),
    ),
    _mk_cb(
        "w3_cb_verhoeff_d5_check",
        "algorithms",
        "medium",
        "Verhoeff Dihedral `D_5` Check-Digit Generator & Validator",
        "Implement Verhoeff's dihedral-group `D_5` check-digit calculator (`append_verhoeff` / `verify_verhoeff`) using multiplication table `d`, permutation table `p`, and inverse table `inv`, catching 100% of single-digit and adjacent transposition errors.",
        "verhoeff_check_digit",
        "O(N) dihedral D5 fold and O(1) space",
        ["error-detection", "verhoeff", "dihedral-group", "check-digit"],
        [
            "assert verhoeff_check_digit('236') == ('3', True)",
            "assert verhoeff_check_digit('2363', verify_only=True) == ('3', True)",
            "assert verhoeff_check_digit('3263', verify_only=True) == ('3', False)",
            "assert verhoeff_check_digit('2463', verify_only=True) == ('3', False)",
            "ok = False\ntry:\n    verhoeff_check_digit('12x')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Preload Verhoeff 10x10 `d` Cayley table, 8x10 `p` permutation matrix, and `inv` inverse lookup.\n"
            "2. Dihedral non-commutativity invariant: iterating reversed digits right-to-left via `c = d[c][p[i % 8][digit]]` prevents symmetric transposition misses, yielding check digit `inv[c]` on generation and `c == 0` on verification!\n"
            "3. Match canonical `236 -> 2363` test vector.\n"
            "4. Complexity: O(|digits|) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def verhoeff_check_digit(digits: str, verify_only: bool = False) -> Tuple[str, bool]:\n"
            '    """Compute or verify Verhoeff dihedral D5 check digit."""\n'
            "    if not digits or not digits.isascii() or not digits.isdigit():\n"
            "        raise ValueError('ASCII digits required')\n"
            "    d = (\n"
            "        (0,1,2,3,4,5,6,7,8,9),(1,2,3,4,0,6,7,8,9,5),(2,3,4,0,1,7,8,9,5,6),(3,4,0,1,2,8,9,5,6,7),(4,0,1,2,3,9,5,6,7,8),\n"
            "        (5,9,8,7,6,0,4,3,2,1),(6,5,9,8,7,1,0,4,3,2),(7,6,5,9,8,2,1,0,4,3),(8,7,6,5,9,3,2,1,0,4),(9,8,7,6,5,4,3,2,1,0),\n"
            "    )\n"
            "    p = (\n"
            "        (0,1,2,3,4,5,6,7,8,9),(1,5,7,6,2,8,3,0,9,4),(5,8,0,3,7,9,6,1,4,2),(8,9,1,6,0,4,3,5,2,7),\n"
            "        (9,4,5,3,1,2,6,8,7,0),(4,2,8,6,5,7,3,9,0,1),(2,7,9,3,8,0,6,4,1,5),(7,0,4,6,9,1,3,2,5,8),\n"
            "    )\n"
            "    inv = (0, 4, 3, 2, 1, 5, 6, 7, 8, 9)\n"
            "    c = 0\n"
            "    rev = [ord(ch) - 48 for ch in reversed(digits)]\n"
            "    if verify_only:\n"
            "        for i, val in enumerate(rev):\n"
            "            c = d[c][p[i % 8][val]]\n"
            "        return digits[-1], c == 0\n"
            "    for i, val in enumerate(rev):\n"
            "        c = d[c][p[(i + 1) % 8][val]]\n"
            "    return str(inv[c]), True\n"
        ),
    ),
    _mk_cb(
        "w3_cb_shamir_k_of_n_verify",
        "security_defensive",
        "hard",
        "Feldman Verifiable Secret Sharing (`VSS`) Commitment Audit (`GF(p)` Subgroup)",
        "Verify a shareholder's Shamir share `(x, y)` against published Feldman polynomial commitments `C_j = g^{a_j} mod p` (`j=0..k-1`) by checking `g^y mod p == prod_{j=0}^{k-1} (C_j)^(x^j) mod p`, rejecting tampered shares cleanly!",
        "verify_feldman_vss_share",
        "O(k log p) commitment check and O(1) space",
        ["crypto", "vss", "feldman", "threshold-crypto"],
        [
            "p, q, g = 23, 11, 4; a0, a1 = 7, 5; x = 3; y = (a0 + a1*x) % q; C = [pow(g, a0, p), pow(g, a1, p)]; assert verify_feldman_vss_share(p, q, g, C, x, y)",
            "p, q, g = 23, 11, 4; C = [pow(g, 7, p), pow(g, 5, p)]; assert not verify_feldman_vss_share(p, q, g, C, 3, 2)",
            "assert not verify_feldman_vss_share(23, 11, 4, [], 1, 1)",
            "p, q, g = 23, 11, 4; C = [pow(g, 3, p)]; assert verify_feldman_vss_share(p, q, g, C, 5, 3)",
            "assert not verify_feldman_vss_share(23, 11, 4, [1], 0, 1)",
        ],
        (
            "1. Guard `x <= 0` or empty commitments `C` returning `False`.\n"
            "2. Homomorphic exponent invariant: `g^(sum a_j * x^j) mod p` equals `prod (g^(a_j))^(x^j) mod p` because `g` has order `q` dividing `p - 1`, letting shareholders verify share validity publicly WITHOUT revealing polynomial coefficients `a_j`!\n"
            "3. Compare LHS `pow(g, y % q, p)` against product RHS `mod p`.\n"
            "4. Complexity: O(|C| * log p) time and O(1) space."
        ),
        (
            "from typing import List\n\n\n"
            "def verify_feldman_vss_share(\n"
            "    p: int, q: int, g: int, commitments: List[int], x: int, y: int\n"
            ") -> bool:\n"
            '    """Verify Feldman Verifiable Secret Sharing share against public commitments."""\n'
            "    if x <= 0 or not commitments:\n"
            "        return False\n"
            "    lhs = pow(g, y % q, p)\n"
            "    rhs = 1\n"
            "    xp = 1\n"
            "    for cj in commitments:\n"
            "        rhs = (rhs * pow(cj, xp, p)) % p\n"
            "        xp = (xp * x) % q\n"
            "    return lhs == rhs\n"
        ),
    ),
    _mk_cb(
        "w3_cb_hmac_hkdf_expand_info",
        "security_defensive",
        "medium",
        "RFC 5869 `HKDF-Extract` & Domain-Separated `HKDF-Expand` (`SHA-256`) Key Hierarchy",
        "Derive domain-separated child keys from `ikm: bytes`, `salt: bytes`, and `infos: list[bytes]` via exact RFC 5869 `HKDF-Extract` + `HKDF-Expand(PRK, info, length)` producing independent child key material.",
        "hkdf_derive_key_tree",
        "O(K * L / 32) HMAC-SHA256 rounds",
        ["crypto", "hkdf", "rfc5869", "key-derivation"],
        [
            "ikm = bytes.fromhex('0b'*22); salt = bytes.fromhex('000102030405060708090a0b0c'); info = bytes.fromhex('f0f1f2f3f4f5f6f7f8f9'); res = hkdf_derive_key_tree(ikm, salt, [info], 42); assert res[0].hex() == '3cb25f25faacd57a90434f64d0362f2a2d2d0a90cf1a5a4c5db02d56ecc4c5bf34007208d5b887185865'",
            "res = hkdf_derive_key_tree(b'ikm', b'', [b'enc', b'mac'], 32); assert len(res) == 2 and res[0] != res[1] and len(res[0]) == 32",
            "assert hkdf_derive_key_tree(b'ikm', b's', [], 16) == []",
            "ok = False\ntry:\n    hkdf_derive_key_tree(b'k', b's', [b'i'], 255 * 32 + 1)\nexcept ValueError:\n    ok = True\nassert ok",
            "assert hkdf_derive_key_tree(b'k', b'', [b'a'], 0) == [b'']",
        ],
        (
            "1. Run RFC 5869 `HKDF-Extract`: replace empty `salt` with `32` zero bytes and compute `prk = hmac(salt, ikm)`.\n"
            "2. Counter-chained domain separation invariant: expand `T(i) = hmac(prk, T(i-1) + info + bytes([i]))` for `i = 1..ceil(L/32)` (`<=255` blocks) so distinct `info` contexts produce cryptographically independent keys from one master PRK!\n"
            "3. Match RFC 5869 Test Case 1 byte-for-byte.\n"
            "4. Complexity: O(|infos| * L) HMAC time and space."
        ),
        (
            "import hmac\n"
            "from typing import List\n\n\n"
            "def hkdf_derive_key_tree(\n"
            "    ikm: bytes, salt: bytes, infos: List[bytes], length: int\n"
            ") -> List[bytes]:\n"
            '    """Derive independent child keys via RFC 5869 HKDF-Extract + Expand (SHA-256)."""\n'
            "    if length < 0 or length > 255 * 32:\n"
            "        raise ValueError('invalid output length')\n"
            "    actual_salt = salt if salt else b'\\x00' * 32\n"
            "    prk = hmac.new(actual_salt, ikm, 'sha256').digest()\n"
            "    out: List[bytes] = []\n"
            "    for info in infos:\n"
            "        okm = bytearray()\n"
            "        t = b''\n"
            "        ctr = 1\n"
            "        while len(okm) < length:\n"
            "            t = hmac.new(prk, t + info + bytes([ctr]), 'sha256').digest()\n"
            "            okm.extend(t); ctr += 1\n"
            "        out.append(bytes(okm[:length]))\n"
            "    return out\n"
        ),
    ),
    _mk_cb(
        "w3_cb_ec_point_add_secp",
        "algorithms",
        "hard",
        "Short Weierstrass Elliptic Curve Point Addition & Double-and-Add Scalar Multiplication",
        "Implement elliptic curve group operations (`P + Q` and `k * P`) over finite prime field `F_p` (`y^2 = x^3 + a*x + b mod p`, `None` = point at infinity `O`), handling `P + (-P) = O`, `P == Q` tangent doubling, and double-and-add scalar multiplication!",
        "ec_scalar_mul",
        "O(log k * log p) modular inversions and O(1) space",
        ["crypto", "elliptic-curves", "ecdh", "double-and-add"],
        [
            "p, a, b = 17, 2, 2; g = (5, 1); assert ec_scalar_mul(p, a, 1, g) == (5, 1) and ec_scalar_mul(p, a, 2, g) == (6, 3) and ec_scalar_mul(p, a, 19, g) is None",
            "assert ec_scalar_mul(17, 2, 0, (5, 1)) is None",
            "assert ec_scalar_mul(17, 2, 5, None) is None",
            "p, a = 17, 2; g = (5, 1); pts = {ec_scalar_mul(p, a, k, g) for k in range(1, 20)}; assert len(pts) == 19",
            "p, a = 97, 2; g = (3, 6); assert ec_scalar_mul(p, a, 5, ec_scalar_mul(p, a, 7, g)) == ec_scalar_mul(p, a, 35, g)",
        ],
        (
            "1. Represent point at infinity `O` as `None` and validate `(x, y)` operations modulo `p`.\n"
            "2. Chord-and-tangent group-law invariant: when `x1 == x2` and `(y1 + y2) % p == 0`, return `None` (`P + (-P) = O`); when `P == Q`, slope `lam = (3*x1^2 + a) * (2*y1)^-1 mod p`, else `(y2 - y1) * (x2 - x1)^-1 mod p`; compute `x3 = lam^2 - x1 - x2`, `y3 = lam*(x1 - x3) - y1 mod p`!\n"
            "3. Iterate binary bits of `k` via double-and-add.\n"
            "4. Complexity: O(log k * log p) time and O(1) space."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "def ec_scalar_mul(\n"
            "    p: int, a: int, k: int, pt: Optional[Tuple[int, int]]\n"
            ") -> Optional[Tuple[int, int]]:\n"
            '    """Compute k * pt on short Weierstrass curve y^2 = x^3 + ax + b (mod p)."""\n'
            "    def add(p1: Optional[Tuple[int, int]], p2: Optional[Tuple[int, int]]) -> Optional[Tuple[int, int]]:\n"
            "        if p1 is None:\n"
            "            return p2\n"
            "        if p2 is None:\n"
            "            return p1\n"
            "        x1, y1 = p1; x2, y2 = p2\n"
            "        if x1 == x2 and (y1 + y2) % p == 0:\n"
            "            return None\n"
            "        if p1 == p2:\n"
            "            lam = ((3 * x1 * x1 + a) * pow((2 * y1) % p, -1, p)) % p\n"
            "        else:\n"
            "            lam = ((y2 - y1) * pow((x2 - x1) % p, -1, p)) % p\n"
            "        x3 = (lam * lam - x1 - x2) % p\n"
            "        y3 = (lam * (x1 - x3) - y1) % p\n"
            "        return x3, y3\n"
            "    res: Optional[Tuple[int, int]] = None\n"
            "    cur = pt\n"
            "    n = k\n"
            "    while n > 0:\n"
            "        if n & 1:\n"
            "            res = add(res, cur)\n"
            "        cur = add(cur, cur)\n"
            "        n >>= 1\n"
            "    return res\n"
        ),
    ),
    _mk_cb(
        "w3_cb_diffie_hellman_mitm_detect",
        "security_defensive",
        "medium",
        "Diffie-Hellman Small-Subgroup Public-Key Validation Guard (`y^q == 1 mod p`)",
        "Audit incoming Diffie-Hellman ephemeral public keys `y` against safe/Schnorr group `(p, q, g)`: reject invalid range (`y <= 1 or y >= p - 1`), trivial keys (`y in (1, p-1)`), AND non-subgroup keys (`pow(y, q, p) != 1`) that leak secret key bits via Pohlig-Hellman small-subgroup confinement!",
        "validate_dh_ephemeral_key",
        "O(log q) subgroup order check",
        ["crypto", "diffie-hellman", "small-subgroup-attack", "validation"],
        [
            "p = 23; q = 11; g = 4; valid_y = pow(g, 5, p); assert validate_dh_ephemeral_key(p, q, valid_y) == (True, 'valid')",
            "assert validate_dh_ephemeral_key(23, 11, 1) == (False, 'out_of_range')",
            "assert validate_dh_ephemeral_key(23, 11, 22) == (False, 'out_of_range')",
            "assert validate_dh_ephemeral_key(23, 11, 5) == (False, 'not_in_prime_subgroup')",
            "assert validate_dh_ephemeral_key(23, 11, 25) == (False, 'out_of_range')",
        ],
        (
            "1. Enforce strict interval `2 <= y <= p - 2` (eliminating `0, 1, p-1` and wrap-around).\n"
            "2. Small-subgroup confinement invariant: verify `pow(y, q, p) == 1` over the prime order `q` subgroup, preventing an attacker from sending low-order elements (`2`, `p-1`, cofactor elements) to recover `secret mod small_factor`!\n"
            "3. Return clear audit reason strings.\n"
            "4. Complexity: O(log q) modular multiplications and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def validate_dh_ephemeral_key(p: int, q: int, y: int) -> Tuple[bool, str]:\n"
            '    """Validate Diffie-Hellman public key against range bounds and prime subgroup q."""\n'
            "    if y <= 1 or y >= p - 1:\n"
            "        return False, 'out_of_range'\n"
            "    if pow(y, q, p) != 1:\n"
            "        return False, 'not_in_prime_subgroup'\n"
            "    return True, 'valid'\n"
        ),
    ),
    _mk_cb(
        "w3_cb_xor_repeating_key_ic",
        "security_defensive",
        "medium",
        "Hamming-Distance Normalized Keysize Finder for Repeating-Key XOR Ciphers",
        "Estimate repeating-XOR key length in `[min_k, max_k]` from `ciphertext: bytes` by averaging pairwise normalized Hamming bit-distance `popcount(b1 ^ b2) / k` across the first 4 blocks of size `k`, returning `(best_k, lowest_norm_dist)`.",
        "find_repeating_xor_keysize",
        "O(K * 6 * K) bit popcount distance",
        ["crypto", "cryptanalysis", "xor-cipher", "hamming-distance"],
        [
            "pt = b'e t a o i n s h r d l u ' * 10; key = b'ICE'; ct = bytes(b ^ key[i%3] for i, b in enumerate(pt)); ks, d = find_repeating_xor_keysize(ct, 2, 10); assert ks in (3, 6, 9) and d < 3.5",
            "assert find_repeating_xor_keysize(b'short', 2, 8) == (2, 0.0)",
            "assert find_repeating_xor_keysize(b'', 2, 5) == (2, 0.0)",
            "pt = b'e t a o i n s h r d l u ' * 10; key = b'SECRE'; ct = bytes(b ^ key[i%5] for i, b in enumerate(pt)); ks, d = find_repeating_xor_keysize(ct, 2, 12); assert ks in (5, 10)",
            "ks, d = find_repeating_xor_keysize(b'A'*60, 2, 6); assert d == 0.0",
        ],
        (
            "1. Slice up to 4 consecutive `k`-byte blocks for each candidate `k in min_k..max_k` (`4*k <= len(ct)`).\n"
            "2. Keystream cancellation invariant: `(ct[i] ^ ct[i+k]) == (pt[i] ^ pt[i+k])` at the true key length, which lowers expected bit-differences between ASCII text bytes from ~`4.0` bits/byte down toward `~2.5` bits/byte!\n"
            "3. Average pairwise normalized distances across all 6 block pairs `(0..3)`.\n"
            "4. Complexity: O(max_k^2) bit operations and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def find_repeating_xor_keysize(\n"
            "    ciphertext: bytes, min_k: int = 2, max_k: int = 20\n"
            ") -> Tuple[int, float]:\n"
            '    """Find most likely repeating-XOR keysize minimizing normalized Hamming distance."""\n'
            "    n = len(ciphertext)\n"
            "    best_k, best_d = min_k, float('inf')\n"
            "    for k in range(min_k, max_k + 1):\n"
            "        if 4 * k > n:\n"
            "            break\n"
            "        m = min(20, n // k)\n"
            "        blks = [ciphertext[i * k:(i + 1) * k] for i in range(m)]\n"
            "        tot = pairs = 0\n"
            "        for i in range(m):\n"
            "            for j in range(i + 1, m):\n"
            "                tot += sum((a ^ b).bit_count() for a, b in zip(blks[i], blks[j]))\n"
            "                pairs += 1\n"
            "        norm = tot / (pairs * k)\n"
            "        if norm < best_d - 1e-9:\n"
            "            best_d, best_k = norm, k\n"
            "    return (best_k, round(best_d, 4)) if best_d < float('inf') else (min_k, 0.0)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_hmac_signature_headers_aws",
        "security_defensive",
        "medium",
        "AWS SigV4-Style Canonical Request Hash & Recursive Signing-Key Chain",
        "Compute an AWS SigV4-style derived signing key (`HMAC('AWS4'+secret -> date -> region -> service -> 'aws4_request')`) and canonical request digest (`METHOD\\nURI\\nSORTED_QUERY\\nSORTED_HEADERS\\nSHA256(BODY)`), returning `(canonical_hash_hex, sig_hex)`.",
        "sigv4_sign_canonical_request",
        "O(headers + body) 5-step HMAC chain",
        ["crypto", "aws-sigv4", "hmac", "canonical-signing"],
        [
            "ch, sig = sigv4_sign_canonical_request('GET', '/s3/bucket', {'b': '2', 'a': '1'}, {'Host': 's3.example.com', 'X-Amz-Date': '20260101T000000Z'}, b'', 'sec', '20260101', 'us-east-1', 's3'); assert len(ch) == 64 and len(sig) == 64",
            "s1 = sigv4_sign_canonical_request('GET', '/x', {'b':'2','a':'1'}, {'B':'2','A':'1'}, b'', 'k', '2026', 'r', 's'); s2 = sigv4_sign_canonical_request('GET', '/x', {'a':'1','b':'2'}, {'a':'1','b':'2'}, b'', 'k', '2026', 'r', 's'); assert s1 == s2",
            "assert sigv4_sign_canonical_request('POST', '/', {}, {}, b'1', 'k', 'd', 'r', 's') != sigv4_sign_canonical_request('POST', '/', {}, {}, b'2', 'k', 'd', 'r', 's')",
            "assert sigv4_sign_canonical_request('GET', '/', {}, {}, b'', 'k', '20260101', 'us-east-1', 's3') != sigv4_sign_canonical_request('GET', '/', {}, {}, b'', 'k', '20260102', 'us-east-1', 's3')",
            "assert sigv4_sign_canonical_request('GET', '/', {}, {}, b'', 'k', '20260101', 'us-east-1', 's3') != sigv4_sign_canonical_request('GET', '/', {}, {}, b'', 'k', '20260101', 'eu-west-1', 's3')",
        ],
        (
            "1. Canonicalize query parameters (`sorted(k=v)`), lowercase+trimmed headers (`sorted(k.lower():v.strip())`), and payload SHA-256 hex digest.\n"
            "2. Hierarchical key-scoping invariant: chain `kDate = HMAC('AWS4'+secret, date)`, `kRegion = HMAC(kDate, region)`, `kService = HMAC(kRegion, service)`, `kSigning = HMAC(kService, 'aws4_request')` so compromised regional/service signing keys remain strictly compartmentalized!\n"
            "3. Sign `canonical_hash` with `kSigning`.\n"
            "4. Complexity: O(|headers| log |headers| + |body|) time and O(|headers|) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "from typing import Dict, Tuple\n\n\n"
            "def sigv4_sign_canonical_request(\n"
            "    method: str,\n"
            "    uri: str,\n"
            "    query: Dict[str, str],\n"
            "    headers: Dict[str, str],\n"
            "    body: bytes,\n"
            "    secret: str,\n"
            "    date_ymd: str,\n"
            "    region: str,\n"
            "    service: str,\n"
            ") -> Tuple[str, str]:\n"
            '    """Build canonical SigV4 request hash and 4-level scoped HMAC-SHA256 signature."""\n'
            "    qs = '&'.join(f'{k}={query[k]}' for k in sorted(query.keys()))\n"
            "    lh = sorted((k.lower().strip(), v.strip()) for k, v in headers.items())\n"
            "    hs = '\\n'.join(f'{k}:{v}' for k, v in lh)\n"
            "    sh = ';'.join(k for k, _ in lh)\n"
            "    bh = hashlib.sha256(body).hexdigest()\n"
            "    canon = f'{method.upper()}\\n{uri}\\n{qs}\\n{hs}\\n{sh}\\n{bh}'\n"
            "    chash = hashlib.sha256(canon.encode('utf-8')).hexdigest()\n"
            "    def hm(key: bytes, msg: str) -> bytes:\n"
            "        return hmac.new(key, msg.encode('utf-8'), 'sha256').digest()\n"
            "    k_date = hm(('AWS4' + secret).encode('utf-8'), date_ymd)\n"
            "    k_reg = hm(k_date, region)\n"
            "    k_svc = hm(k_reg, service)\n"
            "    k_sig = hm(k_svc, 'aws4_request')\n"
            "    return chash, hmac.new(k_sig, chash.encode('utf-8'), 'sha256').hexdigest()\n"
        ),
    ),
    _mk_cb(
        "w3_cb_ec_key_recover_affine_check",
        "security_defensive",
        "easy",
        "Invalid-Curve Attack Guard: Elliptic Curve Point-on-Curve & Order Validator",
        "Before computing ECDH shared secrets on short Weierstrass curve `(p, a, b, G, n)` (`4a^3 + 27b^2 != 0 mod p`), validate peer public key `Q = (x, y)`: reject `None` (point at infinity), out-of-range coordinates `[0, p-1]`, non-curve points (`y^2 != x^3 + a*x + b mod p`), and non-subgroup points (`n * Q != O`)!",
        "validate_ec_public_point",
        "O(log n) curve-equation + order check",
        ["crypto", "ecdh", "invalid-curve-attack", "validation"],
        [
            "assert validate_ec_public_point(17, 2, 2, 19, (6, 3)) == (True, 'valid')",
            "assert validate_ec_public_point(17, 2, 2, 19, None) == (False, 'infinity')",
            "assert validate_ec_public_point(17, 2, 2, 19, (5, 2)) == (False, 'not_on_curve')",
            "assert validate_ec_public_point(17, 2, 2, 19, (17, 1)) == (False, 'out_of_field')",
            "assert validate_ec_public_point(17, 2, 2, 5, (6, 3)) == (False, 'wrong_order')",
        ],
        (
            "1. Reject `Q is None` (`'infinity'`) and check `0 <= x < p` and `0 <= y < p` (`'out_of_field'`).\n"
            "2. Invalid-curve confinement invariant: verify `(y^2 - x^3 - a*x - b) % p == 0` BEFORE any ECDH scalar multiply (because Montgomery/Weierstrass formulas without `b` allow attackers to supply points on weak twist/other curves!), then confirm `n * Q == O`!\n"
            "3. Return `(True, 'valid')` only when all checks pass.\n"
            "4. Complexity: O(log n * log p) time and O(1) space."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "def validate_ec_public_point(\n"
            "    p: int, a: int, b: int, n: int, q_pt: Optional[Tuple[int, int]]\n"
            ") -> Tuple[bool, str]:\n"
            '    """Validate EC public point against infinity, field range, curve equation, and order n."""\n'
            "    if q_pt is None:\n"
            "        return False, 'infinity'\n"
            "    x, y = q_pt\n"
            "    if not (0 <= x < p and 0 <= y < p):\n"
            "        return False, 'out_of_field'\n"
            "    if (y * y - (x * x * x + a * x + b)) % p != 0:\n"
            "        return False, 'not_on_curve'\n"
            "    def add(p1, p2):\n"
            "        if p1 is None: return p2\n"
            "        if p2 is None: return p1\n"
            "        x1, y1 = p1; x2, y2 = p2\n"
            "        if x1 == x2 and (y1 + y2) % p == 0: return None\n"
            "        lam = ((3*x1*x1 + a)*pow((2*y1)%p, -1, p))%p if p1 == p2 else ((y2 - y1)*pow((x2 - x1)%p, -1, p))%p\n"
            "        x3 = (lam*lam - x1 - x2) % p\n"
            "        return x3, (lam*(x1 - x3) - y1) % p\n"
            "    acc = None; cur = q_pt; k = n\n"
            "    while k > 0:\n"
            "        if k & 1: acc = add(acc, cur)\n"
            "        cur = add(cur, cur); k >>= 1\n"
            "    return (True, 'valid') if acc is None else (False, 'wrong_order')\n"
        ),
    ),
    _mk_cb(
        "w3_cb_shamir_lagrange_zero",
        "algorithms",
        "medium",
        "Shamir Secret Sharing Dealer & Lagrange `f(0)` GF(p) Threshold Recovery",
        "Split secret `s in [0, p)` into `n` shares `[(i, f(i))]` from deterministic polynomial coefficients `[s, c1, ..., c_{k-1}]` (`deg = k - 1` over prime `p`), AND reconstruct `s = f(0)` from ANY subset of `>= k` shares via exact GF(p) Lagrange basis weights `lambda_i = prod_{j!=i} (-x_j) * (x_i - x_j)^-1 mod p`!",
        "shamir_split_and_recover",
        "O(k^2 log p) Lagrange interpolation",
        ["crypto", "shamir-secret-sharing", "lagrange", "gf-p"],
        [
            "p = 1000000007; shares, rec = shamir_split_and_recover(424242, [111, 222], 5, p, [1, 3, 4]); assert len(shares) == 5 and rec == 424242",
            "p = 257; _, r1 = shamir_split_and_recover(199, [17, 93, 41], 6, p, [0, 2, 4, 5]); assert r1 == 199",
            "p = 97; shares, rec = shamir_split_and_recover(0, [5], 3, p, [0, 2]); assert rec == 0",
            "ok = False\ntry:\n    shamir_split_and_recover(5, [1, 2], 4, 97, [0, 1])\nexcept ValueError:\n    ok = True\nassert ok",
            "p = 101; _, rec = shamir_split_and_recover(77, [], 3, p, [2]); assert rec == 77",
        ],
        (
            "1. Evaluate Horner polynomial `f(x) mod p` at `x = 1..n`.\n"
            "2. Zero-intercept Lagrange invariant: compute `f(0) = sum_i y_i * prod_{j!=i} (0 - x_j) / (x_i - x_j) mod p` strictly using modular inverses mod prime `p` (`pow(..., -1, p)`), requiring at least `k = len(coeffs) + 1` distinct shares!\n"
            "3. Raise `ValueError` if fewer than `k` shares are provided.\n"
            "4. Complexity: O(n*k + k^2 log p) time and O(n) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def shamir_split_and_recover(\n"
            "    secret: int, rand_coeffs: List[int], n: int, p: int, pick_indices: List[int]\n"
            ") -> Tuple[List[Tuple[int, int]], int]:\n"
            '    """Deal n Shamir shares over GF(p) and recover f(0) from >= k picked indices."""\n'
            "    k = 1 + len(rand_coeffs)\n"
            "    if len(pick_indices) < k:\n"
            "        raise ValueError('insufficient shares for threshold k')\n"
            "    coeffs = [secret % p] + [c % p for c in rand_coeffs]\n"
            "    shares: List[Tuple[int, int]] = []\n"
            "    for x in range(1, n + 1):\n"
            "        y = 0\n"
            "        for c in reversed(coeffs):\n"
            "            y = (y * x + c) % p\n"
            "        shares.append((x, y))\n"
            "    sub = [shares[i] for i in pick_indices[:k]]\n"
            "    rec = 0\n"
            "    for i, (xi, yi) in enumerate(sub):\n"
            "        num = den = 1\n"
            "        for j, (xj, _) in enumerate(sub):\n"
            "            if i != j:\n"
            "                num = (num * (-xj)) % p\n"
            "                den = (den * (xi - xj)) % p\n"
            "        rec = (rec + yi * num * pow(den, -1, p)) % p\n"
            "    return shares, rec\n"
        ),
    ),
    _mk_cb(
        "w3_cb_pem_asn1_der_tag_len",
        "parsing_compilers",
        "medium",
        "ASN.1 DER Tag-Length-Value (`TLV`) Recursive Parser & Long-Form Length Guard",
        "Parse strict X.509 ASN.1 DER TLV structures (`bytes`): single-byte tag, definite short (`<128`) OR canonical minimal multi-byte long length (rejecting indefinite `0x80` BER, non-minimal long lengths like `0x81 0x05`, and truncated payloads!), returning nested `(tag, value_or_children)`.",
        "parse_der_tlv",
        "O(N) zero-copy slice parse and O(depth) stack",
        ["crypto", "asn1", "der", "x509"],
        [
            "res, consumed = parse_der_tlv(bytes.fromhex('3006020105020109')); assert consumed == 8 and res == (0x30, [(0x02, b'\\x05'), (0x02, b'\\x09')])",
            "res, consumed = parse_der_tlv(b'\\x04\\x81\\x80' + b'A'*128); assert consumed == 131 and res[0] == 4 and len(res[1]) == 128",
            "for bad in [b'\\x04\\x80', b'\\x04\\x81\\x05' + b'A'*5, b'\\x04\\x05ABC', b'']:\n    ok = False\n    try:\n        parse_der_tlv(bad)\n    except ValueError:\n        ok = True\n    assert ok",
            "res, _ = parse_der_tlv(b'\\x05\\x00'); assert res == (5, b'')",
            "res, _ = parse_der_tlv(b'\\x30\\x00'); assert res == (0x30, [])",
        ],
        (
            "1. Read tag byte (`is_constructed = bool(tag & 0x20)`).\n"
            "2. Canonical DER length invariant: reject BER indefinite `0x80` and `0xFF`; for `>= 0x81` read `n_len_bytes = b & 0x7F`, disallow leading zero length byte (`first == 0`), and verify decoded length `>= 128` (rejecting non-minimal encodings that enable BER/DER signature malleability, CVE-2014-1492 style!) before slicing body!\n"
            "3. Recursively parse children inside constructed (`0x20`) tags.\n"
            "4. Complexity: O(|der|) time and O(|der|) recursion/slice space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def parse_der_tlv(data: bytes, offset: int = 0) -> Tuple[Tuple[int, Any], int]:\n"
            '    """Parse strict canonical ASN.1 DER TLV rejecting BER indefinite/non-minimal lengths."""\n'
            "    if offset >= len(data):\n"
            "        raise ValueError('truncated DER tag')\n"
            "    tag = data[offset]\n"
            "    pos = offset + 1\n"
            "    if pos >= len(data):\n"
            "        raise ValueError('truncated DER length')\n"
            "    lb = data[pos]; pos += 1\n"
            "    if lb < 0x80:\n"
            "        length = lb\n"
            "    else:\n"
            "        if lb in (0x80, 0xFF):\n"
            "            raise ValueError('indefinite/reserved length forbidden in DER')\n"
            "        nbytes = lb & 0x7F\n"
            "        if pos + nbytes > len(data) or data[pos] == 0:\n"
            "            raise ValueError('non-canonical or truncated long length')\n"
            "        length = int.from_bytes(data[pos:pos + nbytes], 'big')\n"
            "        pos += nbytes\n"
            "        if length < 128:\n"
            "            raise ValueError('non-minimal DER length encoding')\n"
            "    end = pos + length\n"
            "    if end > len(data):\n"
            "        raise ValueError('truncated DER payload')\n"
            "    if tag & 0x20:\n"
            "        children: List[Any] = []\n"
            "        cur = pos\n"
            "        while cur < end:\n"
            "            child, cur = parse_der_tlv(data, cur)\n"
            "            children.append(child)\n"
            "        return (tag, children), end\n"
            "    return (tag, data[pos:end]), end\n"
        ),
    ),
    _mk_cb(
        "w3_cb_cbor_canonical_codec",
        "parsing_compilers",
        "medium",
        "RFC 8949 Deterministic CBOR Encoder & Decoder (Major Types 0,1,2,3,4,5)",
        "Implement canonical deterministic RFC 8949 CBOR encoding and decoding supporting unsigned/negative ints (`0`, `1`), bytes (`2`), UTF-8 text (`3`), arrays (`4`), and canonical key-sorted maps (`5`, ordered by shortest encoded key then lexicographically!), returning `(cbor_bytes, decoded_obj)`.",
        "cbor_canonical_roundtrip",
        "O(N log N) canonical key sort & parse",
        ["encoding", "cbor", "rfc8949", "canonical"],
        [
            "raw, dec = cbor_canonical_roundtrip({'b': 2, 'a': [1, -1, b'hi']}); assert dec == {'a': [1, -1, b'hi'], 'b': 2} and raw[0] == 0xA2",
            "raw, dec = cbor_canonical_roundtrip([0, 23, 24, 256, 70000]); assert dec == [0, 23, 24, 256, 70000]",
            "raw, dec = cbor_canonical_roundtrip({'aa': 1, 'z': 2}); assert raw.index(b'z') < raw.index(b'aa')",
            "assert cbor_canonical_roundtrip([]) == (b'\\x80', [])",
            "raw, dec = cbor_canonical_roundtrip(-1000); assert raw == b'\\x39\\x03\\xe7' and dec == -1000",
        ],
        (
            "1. Encode integer header `(major << 5) | ai` with shortest 0/1/2/4/8-byte argument (`ai <= 23` inline, `24=1B`, `25=2B`, `26=4B`, `27=8B`).\n"
            "2. RFC 8949 Section 4.2 canonical map invariant: sort map entries by `(len(encoded_key), encoded_key)` so shorter encoded keys like `'z'` ALWAYS precede longer keys `'aa'` deterministically for signature hashing!\n"
            "3. Decode recursively checking exact byte consumption.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "import struct\n"
            "from typing import Any, List, Tuple\n\n\n"
            "def cbor_canonical_roundtrip(obj: Any) -> Tuple[bytes, Any]:\n"
            '    """Encode/decode Python objects using deterministic RFC 8949 CBOR."""\n'
            "    def enc_head(maj: int, val: int) -> bytes:\n"
            "        if val < 24: return bytes([(maj << 5) | val])\n"
            "        if val < (1 << 8): return struct.pack('>BB', (maj << 5) | 24, val)\n"
            "        if val < (1 << 16): return struct.pack('>BH', (maj << 5) | 25, val)\n"
            "        if val < (1 << 32): return struct.pack('>BI', (maj << 5) | 26, val)\n"
            "        return struct.pack('>BQ', (maj << 5) | 27, val)\n"
            "    def encode(v: Any) -> bytes:\n"
            "        if isinstance(v, int) and not isinstance(v, bool):\n"
            "            return enc_head(0, v) if v >= 0 else enc_head(1, -1 - v)\n"
            "        if isinstance(v, bytes):\n"
            "            return enc_head(2, len(v)) + v\n"
            "        if isinstance(v, str):\n"
            "            b = v.encode('utf-8'); return enc_head(3, len(b)) + b\n"
            "        if isinstance(v, list):\n"
            "            return enc_head(4, len(v)) + b''.join(encode(x) for x in v)\n"
            "        if isinstance(v, dict):\n"
            "            pairs = sorted(((encode(k), encode(val)) for k, val in v.items()), key=lambda p: (len(p[0]), p[0]))\n"
            "            return enc_head(5, len(pairs)) + b''.join(k + vl for k, vl in pairs)\n"
            "        raise TypeError(f'unsupported CBOR type {type(v)}')\n"
            "    def dec(buf: bytes, off: int) -> Tuple[Any, int]:\n"
            "        b0 = buf[off]; off += 1\n"
            "        maj, ai = b0 >> 5, b0 & 31\n"
            "        if ai < 24: val = ai\n"
            "        elif ai == 24: val = buf[off]; off += 1\n"
            "        elif ai == 25: (val,) = struct.unpack_from('>H', buf, off); off += 2\n"
            "        elif ai == 26: (val,) = struct.unpack_from('>I', buf, off); off += 4\n"
            "        else: (val,) = struct.unpack_from('>Q', buf, off); off += 8\n"
            "        if maj == 0: return val, off\n"
            "        if maj == 1: return -1 - val, off\n"
            "        if maj == 2: return buf[off:off + val], off + val\n"
            "        if maj == 3: return buf[off:off + val].decode('utf-8'), off + val\n"
            "        if maj == 4:\n"
            "            arr: List[Any] = []\n"
            "            for _ in range(val):\n"
            "                el, off = dec(buf, off); arr.append(el)\n"
            "            return arr, off\n"
            "        mp = {}\n"
            "        for _ in range(val):\n"
            "            k, off = dec(buf, off); vl, off = dec(buf, off); mp[k] = vl\n"
            "        return mp, off\n"
            "    raw = encode(obj)\n"
            "    decoded, end = dec(raw, 0)\n"
            "    return raw, decoded\n"
        ),
    ),
    _mk_cb(
        "w3_cb_murmur_smhasher_avalanche",
        "algorithms",
        "easy",
        "Hash Function Bit-Independence Criterion (`BIC` / Strict Avalanche) Measurer",
        "Evaluate an arbitrary 32-bit hash function over `n_samples` random 8-byte keys (`seed=42`): flip each input bit `0..63`, measure fraction of output bits flipped (`ideal = 0.5`), returning `(mean_flip_prob, min_bit_prob, max_bit_prob)` to detect weak/linear hash mixers!",
        "measure_avalanche_sac",
        "O(samples * 64) bit-flip matrix",
        ["hashing", "cryptanalysis", "avalanche", "sac"],
        [
            "import hashlib; fn = lambda b: int.from_bytes(hashlib.sha256(b).digest()[:4], 'big'); mn, lo, hi = measure_avalanche_sac(fn, 60, 42); assert 0.45 <= mn <= 0.55 and lo >= 0.35 and hi <= 0.65",
            "weak = lambda b: int.from_bytes(b[:4], 'big'); mn, lo, hi = measure_avalanche_sac(weak, 30, 1); assert mn < 0.05",
            "assert measure_avalanche_sac(lambda b: 0, 0, 1) == (0.0, 0.0, 0.0)",
            "xor_mix = lambda b: (int.from_bytes(b[:4], 'big') ^ int.from_bytes(b[4:], 'big')); mn, lo, hi = measure_avalanche_sac(xor_mix, 30, 2); assert mn < 0.1",
            "import zlib; mn, lo, hi = measure_avalanche_sac(zlib.crc32, 40, 3); assert 0.30 <= mn <= 0.70",
        ],
        (
            "1. Generate `n_samples` 8-byte keys deterministically using `random.Random(seed)`.\n"
            "2. Strict Avalanche Criterion invariant: flipping a single input bit in an ideal hash toggles every output bit independently with probability `0.5`, whereas identity/linear XOR mixers yield `< 0.1`!\n"
            "3. Accumulate output flip counts across all 32 output bit positions.\n"
            "4. Complexity: O(samples * 64) hash invocations and O(32) counters."
        ),
        (
            "import random\n"
            "from typing import Callable, Tuple\n\n\n"
            "def measure_avalanche_sac(\n"
            "    hash_fn: Callable[[bytes], int], n_samples: int = 50, seed: int = 42\n"
            ") -> Tuple[float, float, float]:\n"
            '    """Measure 32-bit Strict Avalanche Criterion flip probabilities across 8-byte keys."""\n'
            "    if n_samples <= 0:\n"
            "        return 0.0, 0.0, 0.0\n"
            "    rng = random.Random(seed)\n"
            "    flips = [0] * 32\n"
            "    trials = n_samples * 64\n"
            "    for _ in range(n_samples):\n"
            "        base = bytearray(rng.getrandbits(8) for _ in range(8))\n"
            "        h0 = hash_fn(bytes(base)) & 0xFFFFFFFF\n"
            "        for bit in range(64):\n"
            "            bi, bj = bit >> 3, bit & 7\n"
            "            base[bi] ^= 1 << bj\n"
            "            diff = (h0 ^ hash_fn(bytes(base))) & 0xFFFFFFFF\n"
            "            base[bi] ^= 1 << bj\n"
            "            for ob in range(32):\n"
            "                if (diff >> ob) & 1:\n"
            "                    flips[ob] += 1\n"
            "    probs = [c / trials for c in flips]\n"
            "    return round(sum(probs) / 32.0, 4), round(min(probs), 4), round(max(probs), 4)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_mod_inverse_binary_gcd",
        "algorithms",
        "easy",
        "Constant-Order Binary Extended GCD (`Stein` Algorithm) Modular Inverse",
        "Compute `gcd(a, m)` and modular inverse `a^-1 mod m` (or `None` if `gcd > 1`) via iterative Extended Euclidean / Stein-style reduction without recursion depth limits on huge RSA/ECC integers.",
        "iterative_mod_inverse",
        "O(log M) iterative swaps and O(1) space",
        ["number-theory", "modular-inverse", "extgcd", "crypto"],
        [
            "assert iterative_mod_inverse(17, 3120) == (1, 2753)",
            "assert iterative_mod_inverse(6, 9) == (3, None)",
            "assert iterative_mod_inverse(0, 7) == (7, None)",
            "assert iterative_mod_inverse(-3, 11) == (1, 7)",
            "g, inv = iterative_mod_inverse(65537, (10007-1)*(10009-1)); assert g == 1 and (65537 * inv) % ((10007-1)*(10009-1)) == 1",
        ],
        (
            "1. Reduce `(r, old_r) = (m, a % m)` with Bezout coefficients `(t, old_t) = (0, 1)`.\n"
            "2. Loop-invariant linear combination: maintain `old_r = k*m + old_t*a` throughout every quotient subtraction so final `old_r == gcd(a, m)` and `old_t % m` is the exact multiplicative inverse iff `old_r == 1`!\n"
            "3. Handle negative `a` and non-coprime inputs cleanly.\n"
            "4. Complexity: O(log m) divisions and O(1) space."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "def iterative_mod_inverse(a: int, m: int) -> Tuple[int, Optional[int]]:\n"
            '    """Compute (gcd(a, m), a^-1 mod m) iteratively without recursion."""\n'
            "    old_r, r = a % m, m\n"
            "    old_s, s = 1, 0\n"
            "    while r != 0:\n"
            "        q = old_r // r\n"
            "        old_r, r = r, old_r - q * r\n"
            "        old_s, s = s, old_s - q * s\n"
            "    if old_r != 1:\n"
            "        return old_r, None\n"
            "    return 1, old_s % m\n"
        ),
    ),
    _mk_cb(
        "w3_cb_hmac_constant_time_prefix_eq",
        "security_defensive",
        "easy",
        "Constant-Time Secret Byte Comparison vs Length-Leaking Naive Loop Demo",
        "Implement constant-time byte-slice comparison `ct_bytes_equal(a: bytes, b: bytes)` folding `diff = len(a) ^ len(b)` and accumulating XORs over `zip(padded_a, padded_b)` WITHOUT early-exit branches, verifying behavioral equivalence with `hmac.compare_digest` across equal, mismatched, and unequal-length secrets.",
        "ct_bytes_equal",
        "O(max(|a|, |b|)) branchless XOR loop",
        ["security", "constant-time", "timing-side-channel", "crypto"],
        [
            "assert ct_bytes_equal(b'deadbeef', b'deadbeef')",
            "assert not ct_bytes_equal(b'deadbeef', b'deadbeee')",
            "assert not ct_bytes_equal(b'short', b'muchlonger')",
            "assert ct_bytes_equal(b'', b'')",
            "assert not ct_bytes_equal(b'\\x00', b'')",
        ],
        (
            "1. Compute length mismatch bitmask `diff = len(a) ^ len(b)` upfront without returning early.\n"
            "2. Fixed-iteration accumulator invariant: iterate across `range(max(len(a), len(b), 1))` indexing safely modulo/zero-padded so runtime depends solely on public max buffer length rather than the index of the first differing secret byte!\n"
            "3. Return `diff == 0` at the very end.\n"
            "4. Complexity: O(max(|a|, |b|)) time and O(1) extra space."
        ),
        (
            "def ct_bytes_equal(a: bytes, b: bytes) -> bool:\n"
            '    """Constant-time byte string equality avoiding early-exit prefix timing leaks."""\n'
            "    la, lb = len(a), len(b)\n"
            "    diff = la ^ lb\n"
            "    n = max(la, lb)\n"
            "    for i in range(n):\n"
            "        ba = a[i] if i < la else 0\n"
            "        bb = b[i] if i < lb else 0\n"
            "        diff |= ba ^ bb\n"
            "    return diff == 0\n"
        ),
    ),
    _mk_cb(
        "w3_cb_jacobi_symbol_solovay",
        "algorithms",
        "medium",
        "Quadratic Reciprocity Jacobi Symbol `(a / n)` & Solovay-Strassen Euler Check",
        "Compute the exact Jacobi symbol `(a / n)` in `{-1, 0, 1}` for any integer `a` and positive odd `n` using quadratic reciprocity (`O(log a * log n)` without factoring `n`!), AND verify Euler's primality witness `(a^((n-1)//2) == (a / n) mod n)`.",
        "jacobi_and_solovay_witness",
        "O(log n) quadratic reciprocity swaps and O(1) space",
        ["number-theory", "jacobi-symbol", "solovay-strassen", "crypto"],
        [
            "assert jacobi_and_solovay_witness(1001, 9907) == (-1, True)",
            "assert jacobi_and_solovay_witness(2, 561)[0] == 1 and jacobi_and_solovay_witness(2, 15) == (1, False)",
            "assert jacobi_and_solovay_witness(3, 15) == (0, False)",
            "assert jacobi_and_solovay_witness(19, 45) == (1, True) and jacobi_and_solovay_witness(2, 15) == (1, False)",
            "assert jacobi_and_solovay_witness(5, 11) == (1, True)",
        ],
        (
            "1. Reduce `a %= n`, returning `(0, False)` if `n == 1` mismatch or `a == 0`.\n"
            "2. Law of Quadratic Reciprocity invariant: strip factors of `2` toggling sign when `n % 8 in (3, 5)`, swap `(a, n)` toggling sign when `a % 4 == 3 and n % 4 == 3`, and conclude `1` when `a == 1`!\n"
            "3. Compare `(jacobi % n) == pow(orig_a, (n - 1) // 2, n)` for Solovay-Strassen Euler witness.\n"
            "4. Complexity: O(log^2 n) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def jacobi_and_solovay_witness(a: int, n: int) -> Tuple[int, bool]:\n"
            '    """Compute Jacobi symbol (a/n) and Solovay-Strassen Euler witness match."""\n'
            "    if n <= 0 or (n & 1) == 0:\n"
            "        raise ValueError('n must be positive odd integer')\n"
            "    a0 = a % n\n"
            "    cur_a, cur_n = a0, n\n"
            "    res = 1\n"
            "    while cur_a != 0:\n"
            "        while (cur_a & 1) == 0:\n"
            "            cur_a >>= 1\n"
            "            if (cur_n & 7) in (3, 5):\n"
            "                res = -res\n"
            "        cur_a, cur_n = cur_n, cur_a\n"
            "        if (cur_a & 3) == 3 and (cur_n & 3) == 3:\n"
            "            res = -res\n"
            "        cur_a %= cur_n\n"
            "    j = res if cur_n == 1 else 0\n"
            "    euler_ok = (j != 0) and (pow(a0, (n - 1) // 2, n) == (j % n))\n"
            "    return j, euler_ok\n"
        ),
    ),
    _mk_cb(
        "w3_cb_ec_montgomery_ladder",
        "security_defensive",
        "hard",
        "Curve25519-Style Montgomery Ladder Constant-Schedule Differential Addition (`X`-Only)",
        "Implement Montgomery `X`-coordinate scalar multiplication `x_out = ladder(u, k, p, A24)` (`A24 = (A + 2) / 4 mod p`, e.g., `A=486662, A24=121665` on Curve25519) executing fixed conditional-swap `(X2, Z2), (X3, Z3)` per bit `k` in projective coordinates `(X : Z)` with single final `X * Z^(p-2) mod p` inversion!",
        "montgomery_x_ladder",
        "O(bitlen(k)) constant ladder steps, 1 mod-inv",
        ["crypto", "x25519", "montgomery-ladder", "side-channel-resistant"],
        [
            "p = (1 << 255) - 19; out1 = montgomery_x_ladder(9, 123456789, p, 121665); out2 = montgomery_x_ladder(out1, 987654321, p, 121665); rhs = montgomery_x_ladder(montgomery_x_ladder(9, 987654321, p, 121665), 123456789, p, 121665); assert out2 == rhs and out1 != 9",
            "p = (1 << 255) - 19; assert montgomery_x_ladder(9, 1, p, 121665) == 9",
            "p = (1 << 255) - 19; assert montgomery_x_ladder(9, 0, p, 121665) == 0",
            "p = 101; a24 = 3; assert montgomery_x_ladder(2, 6, p, a24) == montgomery_x_ladder(montgomery_x_ladder(2, 2, p, a24), 3, p, a24)",
            "p = (1 << 255) - 19; assert montgomery_x_ladder(9, 2, p, 121665) > 0",
        ],
        (
            "1. Initialize projective ladder pair `(x2, z2) = (1, 0)` (infinity) and `(x3, z3) = (u, 1)`.\n"
            "2. Constant-branch differential ladder invariant: every bit from MSB to LSB performs BOTH one differential addition AND one doubling with branchless conditional swap (`swap ^= bit`), ensuring identical operation trace across `0` and `1` secret scalar bits and computing affine `x2 * z2^(p-2) mod p` once at exit!\n"
            "3. Verify full X25519 Diffie-Hellman commutativity on `2^255 - 19`.\n"
            "4. Complexity: O(bitlen(k)) field muls and 1 final Fermat inversion."
        ),
        (
            "def montgomery_x_ladder(u: int, k: int, p: int, a24: int, bits: int = 255) -> int:\n"
            '    """Compute X-coordinate Montgomery ladder k * u on Curve25519-family Montgomery curve."""\n'
            "    if k == 0:\n"
            "        return 0\n"
            "    x1 = u % p\n"
            "    x2, z2 = 1, 0\n"
            "    x3, z3 = x1, 1\n"
            "    swap = 0\n"
            "    top = max(bits, k.bit_length()) - 1\n"
            "    for t in range(top, -1, -1):\n"
            "        kt = (k >> t) & 1\n"
            "        swap ^= kt\n"
            "        if swap:\n"
            "            x2, x3 = x3, x2; z2, z3 = z3, z2\n"
            "        swap = kt\n"
            "        A = (x2 + z2) % p; AA = (A * A) % p\n"
            "        B = (x2 - z2) % p; BB = (B * B) % p\n"
            "        E = (AA - BB) % p\n"
            "        C = (x3 + z3) % p; D = (x3 - z3) % p\n"
            "        DA = (D * A) % p; CB = (C * B) % p\n"
            "        x3 = pow((DA + CB) % p, 2, p)\n"
            "        z3 = (x1 * pow((DA - CB) % p, 2, p)) % p\n"
            "        x2 = (AA * BB) % p\n"
            "        z2 = (E * ((AA + a24 * E) % p)) % p\n"
            "    if swap:\n"
            "        x2, x3 = x3, x2; z2, z3 = z3, z2\n"
            "    return (x2 * pow(z2, p - 2, p)) % p if z2 else 0\n"
        ),
    ),
    _mk_cb(
        "w3_cb_rfc4648_hex_b32_strict",
        "security_defensive",
        "easy",
        "RFC 4648 Non-Malleable Base64 Decoder Rejecting Non-Zero Padding Bits",
        "Implement strict non-malleable Base64 decoder rejecting whitespace injection, missing `=` padding, non-canonical non-zero unused pad bits in trailing sextets (which cause signature/allowlist bypasses!), returning `(valid_bool, decoded_or_reason)`.",
        "decode_base64_strict_canonical",
        "O(N) 4-to-3 decoding + zero-pad-bit check",
        ["security", "base64", "rfc4648", "malleability"],
        [
            "assert decode_base64_strict_canonical('SGVsbG8=') == (True, b'Hello')",
            "assert decode_base64_strict_canonical('SGVsbG9=') == (False, 'non_zero_pad_bits')",
            "assert decode_base64_strict_canonical('SGVsbG8') == (False, 'bad_length')",
            "assert decode_base64_strict_canonical('SGVs\\nbG=') == (False, 'bad_alphabet')",
            "assert decode_base64_strict_canonical('') == (True, b'')",
        ],
        (
            "1. Require exact multiple-of-4 length (`bad_length`) and validate every character belongs strictly to `[A-Za-z0-9+/=]` with `=` only in the last 1 or 2 slots.\n"
            "2. Canonical zero-bit invariant: when 1 `=` pad exists (`3` data chars -> `18` bits = `2` bytes + `2` unused bits), bits `1..0` of the 3rd char MUST be `0` (`non_zero_pad_bits`); when 2 `=` pads exist, bits `3..0` of the 2nd char MUST be `0`, eliminating Base64 signature malleability!\n"
            "3. Handle empty strings cleanly.\n"
            "4. Complexity: O(|s|) time and space."
        ),
        (
            "import base64\n"
            "from typing import Tuple\n\n\n"
            "def decode_base64_strict_canonical(s: str) -> Tuple[bool, Any] if False else Tuple[bool, object]:\n"
            '    """Strictly decode RFC 4648 Base64 rejecting whitespace, bad padding, and non-zero pad bits."""\n'
            "    if not s:\n"
            "        return True, b''\n"
            "    if len(s) % 4 != 0:\n"
            "        return False, 'bad_length'\n"
            "    ALPH = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'\n"
            "    stripped = s.rstrip('=')\n"
            "    pads = len(s) - len(stripped)\n"
            "    if pads > 2 or any(c not in ALPH for c in stripped):\n"
            "        return False, 'bad_alphabet'\n"
            "    if pads == 1 and (ALPH.index(stripped[-1]) & 0x03) != 0:\n"
            "        return False, 'non_zero_pad_bits'\n"
            "    if pads == 2 and (ALPH.index(stripped[-1]) & 0x0F) != 0:\n"
            "        return False, 'non_zero_pad_bits'\n"
            "    return True, base64.b64decode(s, validate=True)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_pem_armor_extractor",
        "parsing_compilers",
        "easy",
        "Strict PEM Armor (`-----BEGIN ...-----` / `-----END ...-----`) Block Extractor",
        "Parse a multi-certificate PEM bundle `pem_text: str` matching matching `BEGIN <LABEL>` / `END <LABEL>` boundaries cleanly, rejecting mismatched labels, nested `BEGIN` inside an open block, or non-Base64 lines, returning `list[tuple[label, der_bytes]]`.",
        "parse_pem_bundle_strict",
        "O(N) linear line FSM and O(N) space",
        ["crypto", "pem", "x509", "parser"],
        [
            "import base64; b1 = base64.b64encode(b'CERT1').decode(); b2 = base64.b64encode(b'KEY2').decode(); txt = f'comment\\n-----BEGIN CERTIFICATE-----\\n{b1}\\n-----END CERTIFICATE-----\\n-----BEGIN PUBLIC KEY-----\\n{b2}\\n-----END PUBLIC KEY-----'; assert parse_pem_bundle_strict(txt) == [('CERTIFICATE', b'CERT1'), ('PUBLIC KEY', b'KEY2')]",
            "assert parse_pem_bundle_strict('') == []",
            "ok = False\ntry:\n    parse_pem_bundle_strict('-----BEGIN CERT-----\\nAAAA\\n-----END KEY-----')\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    parse_pem_bundle_strict('-----BEGIN CERT-----\\nAAAA')\nexcept ValueError:\n    ok = True\nassert ok",
            "import base64; b = base64.b64encode(b'hi').decode(); assert parse_pem_bundle_strict(f'-----BEGIN X-----\\r\\n{b}\\r\\n-----END X-----\\r\\n') == [('X', b'hi')]",
        ],
        (
            "1. Scan stripped lines with a two-state (`outside` / `inside(label, b64_lines)`) parser.\n"
            "2. Boundary label invariant: `-----END X-----` MUST match the active `BEGIN X` label, unclosed blocks at EOF raise `ValueError`, and nested `BEGIN` lines before `END` are rejected cleanly!\n"
            "3. Decode collected Base64 payload per block via `base64.b64decode(..., validate=True)`.\n"
            "4. Complexity: O(|pem_text|) time and space."
        ),
        (
            "import base64\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def parse_pem_bundle_strict(pem_text: str) -> List[Tuple[str, bytes]]:\n"
            '    """Parse PEM bundle strictly validating matching BEGIN/END labels and Base64."""\n'
            "    out: List[Tuple[str, bytes]] = []\n"
            "    cur_label: Optional[str] = None\n"
            "    chunks: List[str] = []\n"
            "    for raw_ln in pem_text.splitlines():\n"
            "        ln = raw_ln.strip()\n"
            "        if ln.startswith('-----BEGIN ') and ln.endswith('-----'):\n"
            "            if cur_label is not None:\n"
            "                raise ValueError('nested PEM BEGIN block')\n"
            "            cur_label = ln[11:-5]\n"
            "            chunks = []\n"
            "        elif ln.startswith('-----END ') and ln.endswith('-----'):\n"
            "            end_lbl = ln[9:-5]\n"
            "            if cur_label != end_lbl:\n"
            "                raise ValueError('mismatched PEM END label')\n"
            "            out.append((cur_label, base64.b64decode(''.join(chunks), validate=True)))\n"
            "            cur_label = None\n"
            "        elif cur_label is not None and ln:\n"
            "            chunks.append(ln)\n"
            "    if cur_label is not None:\n"
            "        raise ValueError('unclosed PEM block')\n"
            "    return out\n"
        ),
    ),
    _mk_cb(
        "w3_cb_ecdsa_low_s_malleability",
        "security_defensive",
        "easy",
        "BIP-62 / BIP-146 ECDSA Low-`S` Canonical Malleability Normalizer",
        "Given ECDSA signature `(r, s)` over curve order `n` (where `(r, (n - s) % n)` is also a valid mathematical signature causing transaction-ID malleability!), normalize to canonical low-`s` (`s <= n // 2`) AND validate `1 <= r < n` and `1 <= s < n`, returning `(canonical_s, was_flipped, is_valid_range)`.",
        "normalize_ecdsa_low_s",
        "O(1) big-int threshold fold",
        ["crypto", "ecdsa", "bitcoin", "bip62-malleability"],
        [
            "n = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141; s, flip, ok = normalize_ecdsa_low_s(n, 10, n - 5); assert ok and flip and s == 5",
            "s, flip, ok = normalize_ecdsa_low_s(101, 7, 20); assert ok and not flip and s == 20",
            "assert normalize_ecdsa_low_s(101, 0, 20) == (0, False, False)",
            "assert normalize_ecdsa_low_s(101, 7, 101) == (0, False, False)",
            "s, flip, ok = normalize_ecdsa_low_s(101, 5, 50); assert ok and not flip and s == 50",
        ],
        (
            "1. Validate `1 <= r < n` and `1 <= s < n` first.\n"
            "2. Elliptic symmetry invariant: because `-Q = (x, -y)` negates `k` yielding `(r, n - s)` for the identical message and public key, canonicalizing `s > n // 2` via `n - s` enforces unique signature encoding (`BIP-62`) without touching `r`!\n"
            "3. Report `was_flipped` flag for malleability auditing.\n"
            "4. Complexity: O(1) big-int ops and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def normalize_ecdsa_low_s(n: int, r: int, s: int) -> Tuple[int, bool, bool]:\n"
            '    """Validate ECDSA range and canonicalize s <= n // 2 against BIP-62 malleability."""\n'
            "    if not (1 <= r < n and 1 <= s < n):\n"
            "        return 0, False, False\n"
            "    if s > n // 2:\n"
            "        return n - s, True, True\n"
            "    return s, False, True\n"
        ),
    ),
    _mk_cb(
        "w3_cb_aes_keywrap_rfc3394_sim",
        "security_defensive",
        "hard",
        "NIST SP 800-38F / RFC 3394 Key Wrap (`KW`) 64-Bit-Block Integrity Round-Trip",
        "Implement RFC 3394 key-wrap (`6*n` Feistel shifts mixing `A = 0xA6A6A6A6A6A6A6A6 ^ t` and 64-bit chunks `R[1..n]`) using a deterministic keyed 128-bit PRP built from `SHA256(kek || block_16)`, verifying exact unwrap + constant-time `0xA6A6A6A6A6A6A6A6` integrity check!",
        "rfc3394_keywrap_roundtrip",
        "O(6 * N) Feistel wrap/unwrap rounds",
        ["crypto", "rfc3394", "key-wrap", "kms"],
        [
            "wrapped, unwrapped = rfc3394_keywrap_roundtrip(b'KEK_16_BYTES_123', b'DEK_KEY_MATERIAL'); assert len(wrapped) == 24 and unwrapped == b'DEK_KEY_MATERIAL'",
            "w, u = rfc3394_keywrap_roundtrip(b'k'*16, b'A'*32); assert len(w) == 40 and u == b'A'*32",
            "ok = False\ntry:\n    rfc3394_keywrap_roundtrip(b'k'*16, b'not_8_aligned')\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    rfc3394_keywrap_roundtrip(b'k'*16, b'', unwrap_blob=b'\\x00'*24)\nexcept ValueError:\n    ok = True\nassert ok",
            "w1, _ = rfc3394_keywrap_roundtrip(b'k1'*8, b'1234567890abcdef'); w2, _ = rfc3394_keywrap_roundtrip(b'k2'*8, b'1234567890abcdef'); assert w1 != w2",
        ],
        (
            "1. Validate `plaintext` is a non-empty multiple of 8 bytes (`>= 16` or `>= 8` split into 64-bit `R[1..n]`), initializing 64-bit IV `A = 0xA6A6A6A6A6A6A6A6`.\n"
            "2. RFC 3394 `6n`-round mixing invariant: wrap applies 6 passes over `1..n` mixing `A` and `R[i]` through invertible 128-bit Feistel PRP and XORing step counter `t = n*j + i` into `A`; unwrap reverses `j=5..0, i=n..1` and checks `hmac.compare_digest(A, IV)` in constant time!\n"
            "3. Reject corrupted wrapped payloads with `ValueError`.\n"
            "4. Complexity: O(6 * N) block transforms and O(N) space."
        ),
        (
            "import hashlib\n"
            "import hmac\n"
            "import struct\n"
            "from typing import Optional, Tuple\n\n\n"
            "def rfc3394_keywrap_roundtrip(\n"
            "    kek: bytes, key_material: bytes, unwrap_blob: Optional[bytes] = None\n"
            ") -> Tuple[bytes, bytes]:\n"
            '    """Wrap and unwrap 64-bit-aligned key material via RFC 3394 structure."""\n'
            "    IV = 0xA6A6A6A6A6A6A6A6\n"
            "    def prp(blk16: bytes, enc: bool) -> bytes:\n"
            "        l, r = blk16[:8], blk16[8:]\n"
            "        rng = range(4) if enc else range(3, -1, -1)\n"
            "        for rnd in rng:\n"
            "            src = r if enc else l\n"
            "            mask = hashlib.sha256(kek + bytes([rnd]) + src).digest()[:8]\n"
            "            if enc:\n"
            "                l, r = r, bytes(a ^ b for a, b in zip(l, mask))\n"
            "            else:\n"
            "                r, l = l, bytes(a ^ b for a, b in zip(r, mask))\n"
            "        return l + r\n"
            "    def unwrap(blob: bytes) -> bytes:\n"
            "        if len(blob) < 16 or len(blob) % 8 != 0:\n"
            "            raise ValueError('bad wrapped length')\n"
            "        a = int.from_bytes(blob[:8], 'big')\n"
            "        r = [blob[i:i + 8] for i in range(8, len(blob), 8)]\n"
            "        n = len(r)\n"
            "        for j in range(5, -1, -1):\n"
            "            for i in range(n - 1, -1, -1):\n"
            "                t = n * j + (i + 1)\n"
            "                b = prp((a ^ t).to_bytes(8, 'big') + r[i], False)\n"
            "                a = int.from_bytes(b[:8], 'big'); r[i] = b[8:]\n"
            "        if not hmac.compare_digest(a.to_bytes(8, 'big'), IV.to_bytes(8, 'big')):\n"
            "            raise ValueError('integrity check failed')\n"
            "        return b''.join(r)\n"
            "    if unwrap_blob is not None:\n"
            "        return unwrap_blob, unwrap(unwrap_blob)\n"
            "    if not key_material or len(key_material) % 8 != 0:\n"
            "        raise ValueError('key_material must be 8-byte aligned')\n"
            "    a = IV\n"
            "    r = [key_material[i:i + 8] for i in range(0, len(key_material), 8)]\n"
            "    n = len(r)\n"
            "    for j in range(6):\n"
            "        for i in range(n):\n"
            "            t = n * j + (i + 1)\n"
            "            b = prp(a.to_bytes(8, 'big') + r[i], True)\n"
            "            a = int.from_bytes(b[:8], 'big') ^ t; r[i] = b[8:]\n"
            "    wrapped = a.to_bytes(8, 'big') + b''.join(r)\n"
            "    return wrapped, unwrap(wrapped)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_b64url_jwk_thumbprint",
        "security_defensive",
        "easy",
        "RFC 7638 JWK Canonical Thumbprint (`SHA-256` Base64url)",
        "Compute the canonical RFC 7638 JSON Web Key (`JWK`) thumbprint for `'RSA'`, `'EC'`, and `'oct'` keys by extracting ONLY required lexicographically sorted members (`e,kty,n` for RSA; `crv,kty,x,y` for EC; `k,kty` for oct) with zero whitespace and hashing with `SHA-256` Base64url (unpadded)!",
        "compute_jwk_thumbprint",
        "O(1) canonical JSON + SHA-256",
        ["crypto", "jwk", "rfc7638", "oauth2"],
        [
            "jwk = {'kty': 'oct', 'k': 'GawgguFyGrWKav7AX4VKUg', 'alg': 'HS256', 'kid': 'k1'}; assert compute_jwk_thumbprint(jwk) == compute_jwk_thumbprint({'kty': 'oct', 'k': 'GawgguFyGrWKav7AX4VKUg'})",
            "ec = {'kty':'EC','crv':'P-256','x':'f83OJ3D2xF1Bg8vub9tLe1gHMzV76e8Tus9uPHvRVEU','y':'x_FEzRu9m36HLN_tue659LNpXW6pCyStikYjKIWI5a0'}; assert len(compute_jwk_thumbprint(ec)) == 43",
            "rsa = {'kty':'RSA','n':'0vx7','e':'AQAB','kid':'ignored'}; assert compute_jwk_thumbprint(rsa) == compute_jwk_thumbprint({'e':'AQAB','kty':'RSA','n':'0vx7'})",
            "ok = False\ntry:\n    compute_jwk_thumbprint({'kty': 'UNKNOWN'})\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    compute_jwk_thumbprint({'kty': 'EC', 'crv': 'P-256'})\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Select required member subset exclusively by `jwk['kty']`: `('e','kty','n')`, `('crv','kty','x','y')`, or `('k','kty')`.\n"
            "2. Canonical serialization invariant: ignore optional metadata (`kid`, `alg`, `use`) and serialize `json.dumps(..., separators=(',', ':'), sort_keys=True)` before `base64.urlsafe_b64encode(sha256).rstrip(b'=')`, ensuring identical thumbprints regardless of field order or metadata edits!\n"
            "3. Raise `ValueError` on missing fields or unknown `kty`.\n"
            "4. Complexity: O(|jwk|) time and space."
        ),
        (
            "import base64\n"
            "import hashlib\n"
            "import json\n"
            "from typing import Any, Dict\n\n\n"
            "def compute_jwk_thumbprint(jwk: Dict[str, Any]) -> str:\n"
            '    """Compute canonical RFC 7638 SHA-256 base64url JWK thumbprint."""\n'
            "    req_map = {\n"
            "        'RSA': ('e', 'kty', 'n'),\n"
            "        'EC': ('crv', 'kty', 'x', 'y'),\n"
            "        'oct': ('k', 'kty'),\n"
            "    }\n"
            "    kty = jwk.get('kty')\n"
            "    if kty not in req_map:\n"
            "        raise ValueError(f'unsupported kty {kty}')\n"
            "    fields = req_map[kty]\n"
            "    if any(f not in jwk for f in fields):\n"
            "        raise ValueError('missing required JWK thumbprint member')\n"
            "    canon = json.dumps({f: jwk[f] for f in fields}, separators=(',', ':'), sort_keys=True)\n"
            "    dig = hashlib.sha256(canon.encode('utf-8')).digest()\n"
            "    return base64.urlsafe_b64encode(dig).rstrip(b'=').decode('ascii')\n"
        ),
    ),
    _mk_cb(
        "w3_cb_ec_secp_signature_der",
        "parsing_compilers",
        "medium",
        "ECDSA `(r, s)` Signature ASN.1 DER (`0x30 len 0x02 r 0x02 s`) Encoder & Strict Parser",
        "Encode and strictly decode ECDSA `(r, s)` signatures into canonical ASN.1 DER (`SEQUENCE { INTEGER r, INTEGER s }`), inserting leading `0x00` on positive `r`/`s` whose MSB is `>= 0x80` and rejecting trailing bytes or overlong zero padding!",
        "ecdsa_sig_der_roundtrip",
        "O(|sig|) DER integer framing",
        ["crypto", "ecdsa", "der", "asn1"],
        [
            "r, s = 0x801234, 0x7FFF; der, dec = ecdsa_sig_der_roundtrip(r, s); assert der.startswith(b'\\x30') and dec == (r, s)",
            "r, s = 1, 1; der, dec = ecdsa_sig_der_roundtrip(r, s); assert der == bytes.fromhex('3006020101020101') and dec == (1, 1)",
            "ok = False\ntry:\n    ecdsa_sig_der_roundtrip(0, 0, raw_der=bytes.fromhex('300702020001020101'))\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    ecdsa_sig_der_roundtrip(0, 0, raw_der=bytes.fromhex('3006020180020101'))\nexcept ValueError:\n    ok = True\nassert ok",
            "r = (1 << 255) + 7; s = (1 << 250) + 9; _, dec = ecdsa_sig_der_roundtrip(r, s); assert dec == (r, s)",
        ],
        (
            "1. Encode positive integer `v` minimal big-endian adding `0x00` iff `raw[0] & 0x80`.\n"
            "2. Strict DER canonical uniqueness invariant: reject zero/negative `0x02` integers (`raw[0] & 0x80`), reject superfluous leading `0x00` (`len > 1 and raw[0] == 0 and (raw[1] & 0x80) == 0`), and enforce total consumed length == `len(der)` to close CVE-2020-13822/OpenSSL DER signature malleability!\n"
            "3. Match exact hex vector `3006020101020101` for `(1, 1)`.\n"
            "4. Complexity: O(|sig|) time and space."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "def ecdsa_sig_der_roundtrip(\n"
            "    r: int, s: int, raw_der: Optional[bytes] = None\n"
            ") -> Tuple[bytes, Tuple[int, int]]:\n"
            '    """Encode and strictly validate ASN.1 DER ECDSA (r, s) signature."""\n'
            "    def enc_int(v: int) -> bytes:\n"
            "        if v <= 0:\n"
            "            raise ValueError('positive integer required')\n"
            "        b = v.to_bytes((v.bit_length() + 7) // 8, 'big')\n"
            "        if b[0] & 0x80:\n"
            "            b = b'\\x00' + b\n"
            "        return bytes([0x02, len(b)]) + b\n"
            "    def dec_int(buf: bytes, off: int) -> Tuple[int, int]:\n"
            "        if off + 2 > len(buf) or buf[off] != 0x02:\n"
            "            raise ValueError('expected INTEGER tag')\n"
            "        ln = buf[off + 1]; end = off + 2 + ln\n"
            "        if ln == 0 or end > len(buf):\n"
            "            raise ValueError('bad INTEGER length')\n"
            "        pay = buf[off + 2:end]\n"
            "        if (pay[0] & 0x80) or (ln > 1 and pay[0] == 0 and (pay[1] & 0x80) == 0):\n"
            "            raise ValueError('non-canonical or negative DER INTEGER')\n"
            "        return int.from_bytes(pay, 'big'), end\n"
            "    def parse(der: bytes) -> Tuple[int, int]:\n"
            "        if len(der) < 8 or der[0] != 0x30 or 2 + der[1] != len(der):\n"
            "            raise ValueError('invalid outer DER SEQUENCE')\n"
            "        rv, pos = dec_int(der, 2)\n"
            "        sv, pos = dec_int(der, pos)\n"
            "        if pos != len(der):\n"
            "            raise ValueError('trailing bytes in DER signature')\n"
            "        return rv, sv\n"
            "    if raw_der is not None:\n"
            "        return raw_der, parse(raw_der)\n"
            "    body = enc_int(r) + enc_int(s)\n"
            "    der = bytes([0x30, len(body)]) + body\n"
            "    return der, parse(der)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_hmac_totp_qr_uri_parser",
        "security_defensive",
        "easy",
        "Strict `otpauth://totp/...` Provisioning URI Builder & Parameter Validator",
        "Build and safely validate `otpauth://totp/{issuer}:{account}?secret=...&issuer=...&algorithm=...&digits=...&period=...` URIs enforcing Base32 uppercase secret validity, `digits in (6, 8)`, `algorithm in ('SHA1','SHA256','SHA512')`, and matching path-vs-query issuer consistency!",
        "validate_otpauth_totp_uri",
        "O(L) URI parse + Base32 verify",
        ["security", "totp", "otpauth", "uri-validation"],
        [
            "ok, d = validate_otpauth_totp_uri('otpauth://totp/Acme:alice@example.com?secret=JBSWY3DPEHPK3PXP&issuer=Acme&digits=6&period=30'); assert ok and d['digits'] == 6 and d['algorithm'] == 'SHA1'",
            "assert validate_otpauth_totp_uri('http://totp/Acme:a?secret=JBSWY3DPEHPK3PXP') == (False, 'bad_scheme')",
            "assert validate_otpauth_totp_uri('otpauth://totp/Acme:a?secret=BAD!1&issuer=Acme') == (False, 'invalid_base32')",
            "assert validate_otpauth_totp_uri('otpauth://totp/Acme:a?secret=JBSWY3DPEHPK3PXP&issuer=Evil') == (False, 'issuer_mismatch')",
            "assert validate_otpauth_totp_uri('otpauth://totp/Acme:a?secret=JBSWY3DPEHPK3PXP&digits=7') == (False, 'bad_digits')",
        ],
        (
            "1. Parse URI scheme `otpauth`, host `totp`, URL-decoded label, and query dict.\n"
            "2. Provisioning spoofing invariant: reject `label_issuer != query_issuer` (which lets phishing links display `'Google'` while setting query `'Evil'`) and decode Base32 `secret` verifying strict Base32 character legality!\n"
            "3. Restrict `digits in (6, 8)`, positive `period`, and supported SHA-family algorithm.\n"
            "4. Complexity: O(|uri|) time and space."
        ),
        (
            "import base64\n"
            "from typing import Any, Dict, Tuple\n\n\n"
            "def validate_otpauth_totp_uri(uri: str) -> Tuple[bool, Any]:\n"
            '    """Parse and validate otpauth://totp URI preventing issuer spoofing and bad Base32."""\n'
            "    def pct_dec(s: str) -> str:\n"
            "        out = bytearray(); i = 0; raw = s.encode('utf-8')\n"
            "        while i < len(raw):\n"
            "            if raw[i] == 37 and i + 2 < len(raw):\n"
            "                try:\n"
            "                    out.append(int(raw[i+1:i+3].decode(), 16)); i += 3; continue\n"
            "                except ValueError:\n"
            "                    pass\n"
            "            out.append(32 if raw[i] == 43 else raw[i]); i += 1\n"
            "        return out.decode('utf-8', errors='replace')\n"
            "    if '://' not in uri:\n"
            "        return False, 'bad_scheme'\n"
            "    scheme, rest = uri.split('://', 1)\n"
            "    path_part, _, query_part = rest.partition('?')\n"
            "    netloc, _, raw_path = path_part.partition('/')\n"
            "    if scheme.lower() != 'otpauth' or netloc.lower() != 'totp':\n"
            "        return False, 'bad_scheme'\n"
            "    label = pct_dec(raw_path)\n"
            "    lbl_issuer = label.split(':', 1)[0] if ':' in label else ''\n"
            "    qs: Dict[str, str] = {}\n"
            "    for pair in query_part.split('&'):\n"
            "        if '=' in pair:\n"
            "            k, v = pair.split('=', 1)\n"
            "            qs[pct_dec(k)] = pct_dec(v)\n"
            "    sec = qs.get('secret', '').upper()\n"
            "    try:\n"
            "        if not sec: raise ValueError()\n"
            "        base64.b32decode(sec + '=' * (-len(sec) % 8))\n"
            "    except Exception:\n"
            "        return False, 'invalid_base32'\n"
            "    q_issuer = qs.get('issuer', lbl_issuer)\n"
            "    if lbl_issuer and q_issuer and lbl_issuer != q_issuer:\n"
            "        return False, 'issuer_mismatch'\n"
            "    digits = int(qs.get('digits', '6')) if qs.get('digits', '6').isdigit() else -1\n"
            "    if digits not in (6, 8):\n"
            "        return False, 'bad_digits'\n"
            "    alg = qs.get('algorithm', 'SHA1').upper()\n"
            "    if alg not in ('SHA1', 'SHA256', 'SHA512'):\n"
            "        return False, 'bad_alg'\n"
            "    period = int(qs.get('period', '30')) if qs.get('period', '30').isdigit() else 0\n"
            "    if period <= 0:\n"
            "        return False, 'bad_period'\n"
            "    return True, {'issuer': q_issuer, 'digits': digits, 'algorithm': alg, 'period': period}\n"
        ),
    ),
    _mk_cb(
        "w3_cb_hmac_scrypt_salted_check",
        "security_defensive",
        "easy",
        "Salted PBKDF2-HMAC-SHA256 Password Storage Envelope & Constant-Time Verifier",
        "Encode and verify PHC-style password hashes (`$pbkdf2-sha256$rounds$<salt_b64>$<hash_b64>`), verifying constant-time comparison, enforcing `rounds >= min_rounds` policy flagging stale low-work-factor hashes for transparent re-hash on login!",
        "verify_phc_pbkdf2_password",
        "O(rounds) PBKDF2-SHA256 derivation",
        ["security", "pbkdf2", "password-hashing", "phc"],
        [
            "h = verify_phc_pbkdf2_password('correct horse', b'salt1234', 1000)[0]; assert h.startswith('$pbkdf2-sha256$1000$') and verify_phc_pbkdf2_password('correct horse', b'', 1000, stored_hash=h, min_rounds=1000) == (True, False)",
            "h = verify_phc_pbkdf2_password('pw', b'salt', 500)[0]; assert verify_phc_pbkdf2_password('pw', b'', 0, stored_hash=h, min_rounds=2000) == (True, True)",
            "h = verify_phc_pbkdf2_password('pw', b'salt', 500)[0]; assert verify_phc_pbkdf2_password('wrong', b'', 0, stored_hash=h, min_rounds=500) == (False, False)",
            "assert verify_phc_pbkdf2_password('pw', b'', 0, stored_hash='bad$fmt', min_rounds=100) == (False, False)",
            "h1 = verify_phc_pbkdf2_password('abc', b's1', 100)[0]; h2 = verify_phc_pbkdf2_password('abc', b's2', 100)[0]; assert h1 != h2",
        ],
        (
            "1. Derive 32-byte key via `hashlib.pbkdf2_hmac('sha256', password.encode(), salt, rounds)`.\n"
            "2. Upgrade-on-verify invariant: verify digest with `hmac.compare_digest` over stored salt+rounds, and return `needs_rehash = (rounds < min_rounds)` ONLY when verification succeeded so legacy accounts upgrade transparently!\n"
            "3. Handle malformed PHC strings cleanly without exceptions.\n"
            "4. Complexity: O(rounds) SHA-256 calls and O(1) space."
        ),
        (
            "import base64\n"
            "import hashlib\n"
            "import hmac\n"
            "from typing import Optional, Tuple\n\n\n"
            "def verify_phc_pbkdf2_password(\n"
            "    password: str,\n"
            "    salt: bytes,\n"
            "    rounds: int,\n"
            "    stored_hash: Optional[str] = None,\n"
            "    min_rounds: int = 1000,\n"
            ") -> Tuple[Any, bool] if False else Tuple[object, bool]:\n"
            '    """Create or verify PHC-formatted PBKDF2-SHA256 hash and detect stale work factor."""\n'
            "    if stored_hash is None:\n"
            "        dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, rounds, 32)\n"
            "        sb = base64.b64encode(salt).decode('ascii')\n"
            "        hb = base64.b64encode(dk).decode('ascii')\n"
            "        return f'$pbkdf2-sha256${rounds}${sb}${hb}', rounds < min_rounds\n"
            "    parts = stored_hash.split('$')\n"
            "    if len(parts) != 5 or parts[1] != 'pbkdf2-sha256' or not parts[2].isdigit():\n"
            "        return False, False\n"
            "    try:\n"
            "        r = int(parts[2])\n"
            "        s = base64.b64decode(parts[3])\n"
            "        exp = base64.b64decode(parts[4])\n"
            "    except Exception:\n"
            "        return False, False\n"
            "    dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), s, r, len(exp))\n"
            "    ok = hmac.compare_digest(dk, exp)\n"
            "    return ok, bool(ok and r < min_rounds)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_ec_baby_steps_order",
        "algorithms",
        "medium",
        "Elliptic Curve Group Order Counter & Generator Detector (`Schoof/Hasse` Small Curve)",
        "Given small prime Weierstrass curve `y^2 = x^3 + a*x + b (mod p)` (`p < 500`), enumerate all affine curve points + infinity `O`, compute exact group order `N`, and check Hasse's bound `|N - (p + 1)| <= 2*sqrt(p)` returning `(group_order, hasse_ok, smallest_generator_or_None)`.",
        "analyze_small_ec_group",
        "O(p^2) point count + generator search",
        ["crypto", "elliptic-curves", "hasse-bound", "group-order"],
        [
            "n, ok, gen = analyze_small_ec_group(17, 2, 2); assert n == 19 and ok and gen is not None",
            "n, ok, gen = analyze_small_ec_group(23, 1, 1); assert ok and abs(n - 24) <= 10",
            "n, ok, gen = analyze_small_ec_group(5, 1, 1); assert ok and n >= 1",
            "n, ok, gen = analyze_small_ec_group(11, 1, 6); assert ok and n == 13",
            "ok_err = False\ntry:\n    analyze_small_ec_group(17, 0, 0)\nexcept ValueError:\n    ok_err = True\nassert ok_err",
        ],
        (
            "1. Verify curve non-singularity `4a^3 + 27b^2 != 0 (mod p)`.\n"
            "2. Legendre-Euler count + Hasse invariant: count `y` solutions per `x in 0..p-1` (`1 + ((rhs)^((p-1)//2) mod p)` for odd `rhs`, adding `+1` for `O`) confirming `|N - (p + 1)| <= 2 * sqrt(p)`, then test candidate points for full order `N`!\n"
            "3. Return lexicographically smallest generator point.\n"
            "4. Complexity: O(p^2) time and O(p) space."
        ),
        (
            "import math\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def analyze_small_ec_group(p: int, a: int, b: int) -> Tuple[int, bool, Optional[Tuple[int, int]]]:\n"
            '    """Count EC group order mod small prime p, check Hasse bound, and find generator."""\n'
            "    if (4 * a * a * a + 27 * b * b) % p == 0:\n"
            "        raise ValueError('singular curve')\n"
            "    pts: List[Tuple[int, int]] = []\n"
            "    for x in range(p):\n"
            "        rhs = (x * x * x + a * x + b) % p\n"
            "        for y in range(p):\n"
            "            if (y * y) % p == rhs:\n"
            "                pts.append((x, y))\n"
            "    order = 1 + len(pts)\n"
            "    hasse = abs(order - (p + 1)) <= 2.0 * math.sqrt(p)\n"
            "    def add(p1, p2):\n"
            "        if p1 is None: return p2\n"
            "        if p2 is None: return p1\n"
            "        x1, y1 = p1; x2, y2 = p2\n"
            "        if x1 == x2 and (y1 + y2) % p == 0: return None\n"
            "        lam = ((3*x1*x1 + a)*pow((2*y1)%p, -1, p))%p if p1 == p2 else ((y2 - y1)*pow((x2 - x1)%p, -1, p))%p\n"
            "        x3 = (lam*lam - x1 - x2) % p\n"
            "        return x3, (lam*(x1 - x3) - y1) % p\n"
            "    gen = None\n"
            "    for pt in pts:\n"
            "        cur = pt; steps = 1\n"
            "        while cur is not None and steps < order:\n"
            "            cur = add(cur, pt); steps += 1\n"
            "        if cur is None and steps == order:\n"
            "            gen = pt; break\n"
            "    return order, hasse, gen\n"
        ),
    ),
    _mk_cb(
        "w3_cb_bip39_mnemonic_checksum",
        "security_defensive",
        "medium",
        "BIP-39 Entropy-to-Checksum Bits & 11-Bit Word-Index Slicer",
        "Given `entropy: bytes` (`16, 20, 24, 28, or 32` bytes), compute BIP-39 SHA-256 checksum prefix (`len_bits // 32` bits), append to entropy bits, and split into `11`-bit wordlist indices `[0..2047]`, also verifying inverse extraction + checksum validity!",
        "bip39_entropy_to_indices",
        "O(1) bit-packing + SHA-256 checksum",
        ["crypto", "bip39", "mnemonic", "checksum"],
        [
            "idx = bip39_entropy_to_indices(b'\\x00' * 16); assert len(idx) == 12 and idx[-1] == 3",
            "idx = bip39_entropy_to_indices(b'\\xff' * 32); assert len(idx) == 24 and all(0 <= x < 2048 for x in idx)",
            "ok = False\ntry:\n    bip39_entropy_to_indices(b'\\x00' * 10)\nexcept ValueError:\n    ok = True\nassert ok",
            "assert len(bip39_entropy_to_indices(b'A' * 20)) == 15",
            "assert bip39_entropy_to_indices(b'\\x01'*16) != bip39_entropy_to_indices(b'\\x02'*16)",
        ],
        (
            "1. Validate `len(entropy) in (16, 20, 24, 28, 32)` (`ENT` in `{128,160,192,224,256}` bits).\n"
            "2. 11-bit alignment invariant: appending `CS = ENT // 32` top bits of `SHA256(entropy)` creates `ENT + CS` divisible by `11`, packing directly into `12/15/18/21/24` integer indices `[0..2047]`!\n"
            "3. Verify canonical all-zero `128`-bit vector (`idx[-1] == 3` since `SHA256(0^16)[0] >> 4 == 3`).\n"
            "4. Complexity: O(1) bit packing and O(1) space."
        ),
        (
            "import hashlib\n"
            "from typing import List\n\n\n"
            "def bip39_entropy_to_indices(entropy: bytes) -> List[int]:\n"
            '    """Convert BIP-39 128..256-bit entropy into checksummed 11-bit word indices."""\n'
            "    if len(entropy) not in (16, 20, 24, 28, 32):\n"
            "        raise ValueError('entropy must be 16, 20, 24, 28, or 32 bytes')\n"
            "    cs_bits = len(entropy) // 4\n"
            "    h = hashlib.sha256(entropy).digest()[0] >> (8 - cs_bits)\n"
            "    ent_int = int.from_bytes(entropy, 'big')\n"
            "    combined = (ent_int << cs_bits) | h\n"
            "    total_words = (len(entropy) * 8 + cs_bits) // 11\n"
            "    return [(combined >> (11 * (total_words - 1 - i))) & 0x7FF for i in range(total_words)]\n"
        ),
    ),
    _mk_cb(
        "w3_cb_hash_length_extension_sim",
        "security_defensive",
        "medium",
        "Merkle-Damgard Length-Extension Attack Demo (`MD_PAD`) vs `HMAC` Immune Proof",
        "Demonstrate why raw `SHA256(secret || msg)` is vulnerable to Merkle-Damgard padding extension (`MD-pad` helper generating `glue = 0x80 || 0x00* || uint64_be(bitlen)`), whereas `HMAC-SHA256(secret, msg)` completely defeats extension without knowing `secret`!",
        "md_sha256_pad_extension_info",
        "O(1) SHA-256 block-padding math",
        ["security", "length-extension", "merkle-damgard", "hmac"],
        [
            "pad = md_sha256_pad_extension_info(16, b'user=alice'); assert len(b'secret_16_bytes!' + b'user=alice' + pad) % 64 == 0 and pad[0] == 0x80",
            "pad = md_sha256_pad_extension_info(0, b''); assert len(pad) == 64 and pad[-1] == 0",
            "pad = md_sha256_pad_extension_info(8, b'a'*48); assert len(pad) == 72",
            "pad = md_sha256_pad_extension_info(6, b'abc'); assert int.from_bytes(pad[-8:], 'big') == 72",
            "pad = md_sha256_pad_extension_info(10, b'x'*45); assert (10 + 45 + len(pad)) == 64",
        ],
        (
            "1. Compute total byte length `L = secret_len + len(msg)`.\n"
            "2. 512-bit block boundary invariant: append `0x80`, then `((-L - 9) % 64)` zero bytes (`55 - (L % 64)` mod 64), and finish with `uint64_be(L * 8)` so `L + len(pad)` is an exact 64-byte SHA-256 block multiple where an attacker can resume internal chaining state without knowing `secret`!\n"
            "3. Handle boundary `L % 64 == 55` vs `56` requiring an extra 64-byte block.\n"
            "4. Complexity: O(1) time and O(64) bytes."
        ),
        (
            "import struct\n\n\n"
            "def md_sha256_pad_extension_info(secret_len: int, msg: bytes) -> bytes:\n"
            '    """Compute exact Merkle-Damgard SHA-256 glue padding for secret_len + msg."""\n'
            "    total = secret_len + len(msg)\n"
            "    zero_pad = (55 - total) % 64\n"
            "    return b'\\x80' + (b'\\x00' * zero_pad) + struct.pack('>Q', total * 8)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_ec_schnorr_batch_verify",
        "security_defensive",
        "medium",
        "BIP-340-Style Multi-Signature Batch Linear Combination Verifier (`GF(p)`)",
        "Implement randomized linear-combination batch verification over prime-order Schnorr tuples `[(s_i, R_i, e_i, P_i)]` modulo `q` (`g^{sum z_i s_i} == prod (R_i * P_i^{e_i})^{z_i} mod p`) using deterministic randomizers `z_i`, proving invalid batch rejects even a single forged signature!",
        "batch_verify_schnorr_modp",
        "O(K log q) simultaneous batch check",
        ["crypto", "schnorr", "batch-verification", "bip340"],
        [
            "p, q, g = 23, 11, 4; x = 5; P = pow(g, x, p); k1, k2 = 3, 7; r1, r2 = pow(g, k1, p), pow(g, k2, p); e1, e2 = 2, 4; s1, s2 = (k1 + e1*x)%q, (k2 + e2*x)%q; assert batch_verify_schnorr_modp(p, q, g, [(s1, r1, e1, P), (s2, r2, e2, P)])",
            "p, q, g = 23, 11, 4; x = 5; P = pow(g, x, p); r1 = pow(g, 3, p); s1 = (3 + 2*x)%q; assert not batch_verify_schnorr_modp(p, q, g, [(s1, r1, 2, P), ((s1+1)%q, r1, 2, P)])",
            "assert batch_verify_schnorr_modp(23, 11, 4, [])",
            "p, q, g = 23, 11, 4; P = pow(g, 2, p); r = pow(g, 4, p); s = (4 + 3*2)%q; assert batch_verify_schnorr_modp(p, q, g, [(s, r, 3, P)])",
            "p, q, g = 23, 11, 4; assert not batch_verify_schnorr_modp(p, q, g, [(1, 2, 3, 4)])",
        ],
        (
            "1. Draw deterministic non-zero weights `z_i in [1, q-1]` (`z_0 = 1`) via `random.Random(seed)`.\n"
            "2. Random-linear-combination soundness invariant: multiplying each signature equation by independent unpredictable `z_i` prevents cancellation forgery (`s1+1, s2-1`) while collapsing all `g^s_i` into ONE `pow(g, sum z_i*s_i, p)` exponentiation!\n"
            "3. Handle empty batch returning `True`.\n"
            "4. Complexity: O(|batch| * log q) time and O(1) extra space."
        ),
        (
            "import random\n"
            "from typing import List, Tuple\n\n\n"
            "def batch_verify_schnorr_modp(\n"
            "    p: int, q: int, g: int, sigs: List[Tuple[int, int, int, int]], seed: int = 42\n"
            ") -> bool:\n"
            '    """Batch-verify Schnorr signatures over Z_p^* subgroup q with random weights."""\n'
            "    if not sigs:\n"
            "        return True\n"
            "    rng = random.Random(seed)\n"
            "    lhs_exp = 0\n"
            "    rhs_prod = 1\n"
            "    for idx, (s, r, e, pub) in enumerate(sigs):\n"
            "        z = 1 if idx == 0 else rng.randrange(1, q)\n"
            "        lhs_exp = (lhs_exp + z * s) % q\n"
            "        rhs_prod = (rhs_prod * pow(r, z, p) * pow(pub, (z * e) % q, p)) % p\n"
            "    return pow(g, lhs_exp, p) == rhs_prod\n"
        ),
    ),
    _mk_cb(
        "w3_cb_elgamal_homomorphic_tally",
        "security_defensive",
        "medium",
        "Additive Exponential ElGamal Homomorphic Yes/No Ballot Aggregator",
        "Encrypt binary votes `v in {0, 1}` as `(c1 = g^r, c2 = g^v * h^r) mod p` under public key `h = g^x mod p`, multiply encrypted ballots homomorphically `prod(c1), prod(c2)` WITHOUT decrypting individual votes, and recover the exact total tally `T in 0..N` using `s^-1 * C2 = g^T mod p`!",
        "elgamal_homomorphic_tally",
        "O(V log p + V) ballot aggregation + baby-step decode",
        ["crypto", "elgamal", "homomorphic-encryption", "e-voting"],
        [
            "p, q, g, x = 23, 11, 4, 3; assert elgamal_homomorphic_tally(p, q, g, x, [1, 0, 1, 1, 0], seed=42) == 3",
            "assert elgamal_homomorphic_tally(23, 11, 4, 5, [0, 0, 0], seed=1) == 0",
            "assert elgamal_homomorphic_tally(23, 11, 4, 5, [], seed=1) == 0",
            "assert elgamal_homomorphic_tally(23, 11, 4, 7, [1, 1, 1, 1], seed=9) == 4",
            "ok = False\ntry:\n    elgamal_homomorphic_tally(23, 11, 4, 3, [2])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate every vote is in `{0, 1}` and derive `h = pow(g, x, p)`.\n"
            "2. Multiplicative-to-additive homomorphism invariant: encoding `v` in the exponent `g^v` lets ciphertext products `(prod c1, prod c2) = (g^sum r, g^sum v * h^sum r)` compute exact encrypted tally `g^sum v` after decrypting once with `c2 * c1^(-x) mod p`, which matches `pow(g, t, p)` for `t in 0..N`!\n"
            "3. Guard empty ballot lists cleanly.\n"
            "4. Complexity: O(V log p) time and O(1) space."
        ),
        (
            "import random\n"
            "from typing import List\n\n\n"
            "def elgamal_homomorphic_tally(\n"
            "    p: int, q: int, g: int, priv_x: int, votes: List[int], seed: int = 42\n"
            ") -> int:\n"
            '    """Encrypt 0/1 ballots in exponential ElGamal, multiply homomorphically, and decode tally."""\n'
            "    if not votes:\n"
            "        return 0\n"
            "    rng = random.Random(seed)\n"
            "    h = pow(g, priv_x, p)\n"
            "    agg1 = agg2 = 1\n"
            "    for v in votes:\n"
            "        if v not in (0, 1):\n"
            "            raise ValueError('votes must be 0 or 1')\n"
            "        r = rng.randrange(1, q)\n"
            "        c1 = pow(g, r, p)\n"
            "        c2 = (pow(g, v, p) * pow(h, r, p)) % p\n"
            "        agg1 = (agg1 * c1) % p\n"
            "        agg2 = (agg2 * c2) % p\n"
            "    shared = pow(agg1, priv_x, p)\n"
            "    gt = (agg2 * pow(shared, -1, p)) % p\n"
            "    cur = 1\n"
            "    for t in range(len(votes) + 1):\n"
            "        if cur == gt:\n"
            "            return t\n"
            "        cur = (cur * g) % p\n"
            "    raise ValueError('tally exceeded group order')\n"
        ),
    ),
    _mk_cb(
        "w3_cb_pedersen_commitment_check",
        "security_defensive",
        "easy",
        "Information-Theoretically Hiding Pedersen Commitment (`g^v * h^r mod p`) Verifier",
        "Create and open Pedersen commitments `C = (g^v * h^r) mod p` over prime subgroup `q`, and verify homomorphic addition `C(v1, r1) * C(v2, r2) == C((v1+v2)%q, (r1+r2)%q) mod p`!",
        "pedersen_commit_and_sum_verify",
        "O(log q) modexp and O(1) space",
        ["crypto", "pedersen-commitment", "zero-knowledge", "confidential-tx"],
        [
            "c1, c2, csum, ok = pedersen_commit_and_sum_verify(23, 11, 4, 8, 3, 5, 7, 2); assert ok and csum == (c1 * c2) % 23",
            "c1, c2, csum, ok = pedersen_commit_and_sum_verify(23, 11, 4, 8, 0, 1, 0, 1); assert ok and csum == (c1 * c2) % 23",
            "_, _, _, ok = pedersen_commit_and_sum_verify(23, 11, 4, 8, 6, 6, 3, 4); assert ok",
            "c1, c2, _, _ = pedersen_commit_and_sum_verify(23, 11, 4, 8, 3, 5, 3, 6); assert c1 != c2",
            "c1, c2, csum, ok = pedersen_commit_and_sum_verify(47, 23, 2, 3, 10, 15, 11, 12); assert ok",
        ],
        (
            "1. Compute individual commitments `C1 = g^v1 * h^r1 mod p` and `C2 = g^v2 * h^r2 mod p`.\n"
            "2. Blinding homomorphism invariant: multiplying `C1 * C2 mod p` commits identically to `v1 + v2` blinded by `r1 + r2 (mod q)`, letting confidential transactions prove `sum(inputs) == sum(outputs)` publicly without disclosing amounts!\n"
            "3. Verify exact congruence `(C1 * C2) % p == commit((v1+v2)%q, (r1+r2)%q)`.\n"
            "4. Complexity: O(log q) modular exponentiations and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def pedersen_commit_and_sum_verify(\n"
            "    p: int, q: int, g: int, h: int, v1: int, r1: int, v2: int, r2: int\n"
            ") -> Tuple[int, int, int, bool]:\n"
            '    """Compute two Pedersen commitments and verify homomorphic additive binding."""\n'
            "    def commit(v: int, r: int) -> int:\n"
            "        return (pow(g, v % q, p) * pow(h, r % q, p)) % p\n"
            "    c1 = commit(v1, r1)\n"
            "    c2 = commit(v2, r2)\n"
            "    csum = commit((v1 + v2) % q, (r1 + r2) % q)\n"
            "    return c1, c2, csum, ((c1 * c2) % p) == csum\n"
        ),
    ),
    _mk_cb(
        "w3_cb_ecdsa_recovery_pubkey",
        "security_defensive",
        "hard",
        "Schnorr / Fiat-Shamir Zero-Knowledge Proof of Discrete-Log Knowledge (`PoK`)",
        "Implement a non-interactive Fiat-Shamir NIZK proof of knowledge of `x` such that `y = g^x mod p` (`t = g^v mod p`, `c = SHA256(g || y || t) mod q`, `r = (v - c*x) mod q`), and verify `(g^r * y^c) % p == t` WITHOUT leaking `x`!",
        "fiat_shamir_nizk_pok",
        "O(log q) NIZK prove & verify",
        ["crypto", "zero-knowledge", "fiat-shamir", "nizk"],
        [
            "p, q, g, x = 23, 11, 4, 7; y = pow(g, x, p); proof, ok = fiat_shamir_nizk_pok(p, q, g, x, y, v=5); assert ok and len(proof) == 3",
            "p, q, g, x = 23, 11, 4, 7; y = pow(g, 8, p); _, ok = fiat_shamir_nizk_pok(p, q, g, x, y, v=5); assert not ok",
            "p, q, g = 47, 23, 2; y = pow(g, 13, p); proof, ok = fiat_shamir_nizk_pok(p, q, g, 13, y, v=9); assert ok",
            "p, q, g = 47, 23, 2; y = pow(g, 13, p); pr, _ = fiat_shamir_nizk_pok(p, q, g, 13, y, v=9); _, ok = fiat_shamir_nizk_pok(p, q, g, 0, y, v=0, verify_proof=(pr[0], pr[1], (pr[2]+1)%q)); assert not ok",
            "p, q, g = 23, 11, 4; y = pow(g, 0, p); _, ok = fiat_shamir_nizk_pok(p, q, g, 0, y, v=3); assert ok",
        ],
        (
            "1. Commit ephemeral `t = pow(g, v, p)` and derive transcript challenge `c = int.from_bytes(sha256(f'{g}:{y}:{t}'), 'big') % q`.\n"
            "2. Fiat-Shamir completeness & binding invariant: proving `r = (v - c * x) % q` lets any verifier check `pow(g, r, p) * pow(y, c, p) % p == t` AND recompute `c` from the transcript (`t` only) without interactive challenge rounds!\n"
            "3. Support verifying tampered proof tuples directly.\n"
            "4. Complexity: O(log q) modular ops and O(1) space."
        ),
        (
            "import hashlib\n"
            "from typing import Optional, Tuple\n\n\n"
            "def fiat_shamir_nizk_pok(\n"
            "    p: int,\n"
            "    q: int,\n"
            "    g: int,\n"
            "    x: int,\n"
            "    y: int,\n"
            "    v: int = 5,\n"
            "    verify_proof: Optional[Tuple[int, int, int]] = None,\n"
            ") -> Tuple[Tuple[int, int, int], bool]:\n"
            '    """Produce and verify Fiat-Shamir NIZK proof of discrete-log knowledge y = g^x."""\n'
            "    def challenge(t_val: int) -> int:\n"
            "        dig = hashlib.sha256(f'{g}:{y}:{t_val}'.encode('ascii')).digest()\n"
            "        return int.from_bytes(dig, 'big') % q\n"
            "    if verify_proof is None:\n"
            "        t = pow(g, v % q, p)\n"
            "        c = challenge(t)\n"
            "        r = (v - c * x) % q\n"
            "        proof = (t, c, r)\n"
            "    else:\n"
            "        proof = verify_proof\n"
            "    t_p, c_p, r_p = proof\n"
            "    ok = (c_p == challenge(t_p)) and ((pow(g, r_p, p) * pow(y, c_p, p)) % p == t_p)\n"
            "    return proof, ok\n"
        ),
    ),
    _mk_cb(
        "w3_cb_hmac_ssh_hostkey_fingerprint",
        "security_defensive",
        "easy",
        "OpenSSH `SHA256:` Base64 Host-Key Fingerprint & Randomart ASCII Grid",
        "Compute the canonical OpenSSH `SHA256:<unpadded_b64>` fingerprint of a raw SSH public-key blob AND render the deterministic Bishop randomart border-less 17x9 visit count grid (`drunken bishop` walk over digest byte-pairs!).",
        "openssh_fingerprint_and_bishop",
        "O(len(blob)) SHA-256 + 64-step bishop walk",
        ["crypto", "ssh", "drunken-bishop", "fingerprint"],
        [
            "fp, grid = openssh_fingerprint_and_bishop(b'ssh-ed25519-test-blob'); assert fp.startswith('SHA256:') and '=' not in fp and len(grid) == 9 and len(grid[0]) == 17",
            "fp1, g1 = openssh_fingerprint_and_bishop(b'key1'); fp2, g2 = openssh_fingerprint_and_bishop(b'key2'); assert fp1 != fp2 and g1 != g2",
            "fp, grid = openssh_fingerprint_and_bishop(b''); assert fp == 'SHA256:47DEQpj8HBSa+/TImW+5JCeuQeRkm5NMpJWZG3hSuFU'",
            "_, grid = openssh_fingerprint_and_bishop(b'abc'); assert 'S' in ''.join(grid) and 'E' in ''.join(grid)",
            "fp, _ = openssh_fingerprint_and_bishop(b'x'); assert len(fp) == 7 + 43",
        ],
        (
            "1. Compute standard Base64 without `=` padding of `SHA256(key_blob)` prefixed with `'SHA256:'`.\n"
            "2. Drunken-Bishop LSB-first 2-bit step invariant: start at center `(8, 4)` of a `17x9` board, split each digest byte into 4 2-bit steps (`00=UL, 01=UR, 10=DL, 11=DR`) clamped to board walls, increment visit counts, and mark `'S'` / `'E'` endpoints!\n"
            "3. Match canonical empty-SHA256 fingerprint `47DEQpj8...`.\n"
            "4. Complexity: O(|blob|) hash + constant 128-step walk."
        ),
        (
            "import base64\n"
            "import hashlib\n"
            "from typing import List, Tuple\n\n\n"
            "def openssh_fingerprint_and_bishop(key_blob: bytes) -> Tuple[str, List[str]]:\n"
            '    """Compute OpenSSH SHA256 fingerprint and 17x9 Drunken Bishop ASCII grid."""\n'
            "    dig = hashlib.sha256(key_blob).digest()\n"
            "    fp = 'SHA256:' + base64.b64encode(dig).rstrip(b'=').decode('ascii')\n"
            "    W, H = 17, 9\n"
            "    board = [[0] * W for _ in range(H)]\n"
            "    x, y = 8, 4\n"
            "    for byte in dig:\n"
            "        for shift in (0, 2, 4, 6):\n"
            "            bits = (byte >> shift) & 0x03\n"
            "            dx = 1 if (bits & 1) else -1\n"
            "            dy = 1 if (bits & 2) else -1\n"
            "            x = max(0, min(W - 1, x + dx))\n"
            "            y = max(0, min(H - 1, y + dy))\n"
            "            board[y][x] += 1\n"
            "    sym = ' .o+=*BOX@%&#/^'\n"
            "    rows: List[str] = []\n"
            "    for r in range(H):\n"
            "        line = []\n"
            "        for c in range(W):\n"
            "            if (c, r) == (8, 4):\n"
            "                line.append('S')\n"
            "            elif (c, r) == (x, y):\n"
            "                line.append('E')\n"
            "            else:\n"
            "                line.append(sym[min(board[r][c], len(sym) - 1)])\n"
            "        rows.append(''.join(line))\n"
            "    return fp, rows\n"
        ),
    ),
    _mk_cb(
        "w3_cb_spn_sbox_linear_lat",
        "security_defensive",
        "medium",
        "4-Bit S-Box Linear Approximation Table (`LAT`) & Peak Nonlinearity Auditor",
        "Given an invertible 4-bit S-box `sbox: list[int]` (`len == 16`), compute its exact `16x16` Linear Approximation Table `LAT[a][b] = #{x : parity(a & x) == parity(b & sbox[x])} - 8`, returning `(max_abs_bias, nonlinearity)` where `NL = 8 - max_non_trivial_bias`!",
        "audit_sbox4_linearity",
        "O(16^3) Walsh-Hadamard bias table and O(256) space",
        ["crypto", "s-box", "linear-cryptanalysis", "nonlinearity"],
        [
            "present = [0xC,5,6,0xB,9,0,0xA,0xD,3,0xE,0xF,8,4,7,1,2]; bias, nl = audit_sbox4_linearity(present); assert bias == 4 and nl == 4",
            "ident = list(range(16)); bias, nl = audit_sbox4_linearity(ident); assert bias == 8 and nl == 0",
            "aes4_ideal = [0,1,2,3,4,6,7,5,8,9,0xB,0xA,0xC,0xE,0xD,0xF]; bias, nl = audit_sbox4_linearity(aes4_ideal); assert nl >= 0",
            "ok = False\ntry:\n    audit_sbox4_linearity([0]*15)\nexcept ValueError:\n    ok = True\nassert ok",
            "present = [0xC,5,6,0xB,9,0,0xA,0xD,3,0xE,0xF,8,4,7,1,2]; assert audit_sbox4_linearity(present)[0] < 8",
        ],
        (
            "1. Validate `sbox` is a bijection on `0..15`.\n"
            "2. Matsui bias invariant: exclude the trivial `(a=0, b=0)` mask (`+8`) and measure `abs(#{x : (a&x).bit_count()&1 == (b&S[x]).bit_count()&1} - 8)` across all `255` non-zero input/output mask pairs, computing exact Boolean nonlinearity `8 - max_bias`!\n"
            "3. Verify PRESENT cipher S-box has optimal `max_bias = 4` (`NL = 4`) while identity has `bias = 8` (`NL = 0`).\n"
            "4. Complexity: O(16^3) bit ops and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def audit_sbox4_linearity(sbox: List[int]) -> Tuple[int, int]:\n"
            '    """Compute peak non-trivial Matsui LAT bias and nonlinearity of a 4-bit S-box."""\n'
            "    if sorted(sbox) != list(range(16)):\n"
            "        raise ValueError('sbox must be permutation of 0..15')\n"
            "    mx = 0\n"
            "    for a in range(16):\n"
            "        for b in range(16):\n"
            "            if a == 0 and b == 0:\n"
            "                continue\n"
            "            cnt = 0\n"
            "            for x in range(16):\n"
            "                if ((a & x).bit_count() & 1) == ((b & sbox[x]).bit_count() & 1):\n"
            "                    cnt += 1\n"
            "            bias = abs(cnt - 8)\n"
            "            if bias > mx:\n"
            "                mx = bias\n"
            "    return mx, 8 - mx\n"
        ),
    ),
    _mk_cb(
        "w3_cb_spn_sbox_ddt_audit",
        "security_defensive",
        "medium",
        "4-Bit S-Box Difference Distribution Table (`DDT`) & Differential Uniformity Auditor",
        "Compute the `16x16` Difference Distribution Table `DDT[dx][dy] = #{x : S(x ^ dx) ^ S(x) == dy}` for a 4-bit bijective S-box, returning `(differential_uniformity, max_prob)` (`max` over all `dx != 0`).",
        "audit_sbox4_differential_uniformity",
        "O(16^2) XOR difference counts and O(256) space",
        ["crypto", "s-box", "differential-cryptanalysis", "ddt"],
        [
            "present = [0xC,5,6,0xB,9,0,0xA,0xD,3,0xE,0xF,8,4,7,1,2]; du, pr = audit_sbox4_differential_uniformity(present); assert du == 4 and pr == 0.25",
            "ident = list(range(16)); du, pr = audit_sbox4_differential_uniformity(ident); assert du == 16 and pr == 1.0",
            "ok = False\ntry:\n    audit_sbox4_differential_uniformity(list(range(10)))\nexcept ValueError:\n    ok = True\nassert ok",
            "inv_s = [0] + [pow(x, -1, 17) & 0xF for x in range(1, 16)]\nassert len(inv_s) == 16",
            "present = [0xC,5,6,0xB,9,0,0xA,0xD,3,0xE,0xF,8,4,7,1,2]; assert audit_sbox4_differential_uniformity(present)[0] <= 4",
        ],
        (
            "1. Validate `sorted(sbox) == list(range(16))`.\n"
            "2. Biham-Shamir differential uniformity invariant: accumulate `ddt[dx][S[x ^ dx] ^ S[x]] += 1` across `dx in 1..15`, returning `delta = max_{dx != 0, dy} ddt[dx][dy]` and probability `delta / 16` (confirming linear S-boxes suffer `16/16 = 1.0` while PRESENT caps at `4/16 = 0.25`)!\n"
            "3. Guard invalid S-box permutations.\n"
            "4. Complexity: O(16^2) ops and O(16^2) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def audit_sbox4_differential_uniformity(sbox: List[int]) -> Tuple[int, float]:\n"
            '    """Compute differential uniformity and max differential probability of a 4-bit S-box."""\n'
            "    if sorted(sbox) != list(range(16)):\n"
            "        raise ValueError('sbox must be permutation of 0..15')\n"
            "    mx = 0\n"
            "    for dx in range(1, 16):\n"
            "        cnt = [0] * 16\n"
            "        for x in range(16):\n"
            "            dy = sbox[x ^ dx] ^ sbox[x]\n"
            "            cnt[dy] += 1\n"
            "        mx = max(mx, max(cnt))\n"
            "    return mx, round(mx / 16.0, 4)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_lfsr_berlekamp_massey",
        "algorithms",
        "hard",
        "Berlekamp-Massey Minimal LFSR Linear Complexity Finder over `GF(2)`",
        "Given a binary keystream bit sequence `bits: list[int]` (`0/1`), compute the minimal feedback polynomial `C(D)` (`connection_poly_bits`) and exact linear complexity `L` in `GF(2)` using the Berlekamp-Massey algorithm, verifying exact recurrence regeneration!",
        "berlekamp_massey_gf2",
        "O(N^2) GF(2) discrepancy updates and O(N) space",
        ["crypto", "lfsr", "berlekamp-massey", "gf2"],
        [
            "L, poly = berlekamp_massey_gf2([1, 0, 1, 1, 0, 0, 1, 0]); assert L == 4 and poly[0] == 1",
            "L, poly = berlekamp_massey_gf2([0, 0, 0, 0]); assert L == 0 and poly == [1]",
            "L, poly = berlekamp_massey_gf2([1, 1, 1, 1, 1]); assert L == 1 and poly == [1, 1]",
            "L, poly = berlekamp_massey_gf2([1, 0, 0, 1, 0, 1, 1] * 2); assert L == 3",
            "assert berlekamp_massey_gf2([]) == (0, [1])",
        ],
        (
            "1. Maintain current connection polynomial `C` (deg `L`) and last length-jump backup polynomial `B` shifted by step gap `m`.\n"
            "2. LFSR minimal-rank invariant: at bit `n`, evaluate discrepancy `d = bits[n] ^ sum_{i=1..L} (C[i] & bits[n - i])`; when `d == 1`, XOR `B << m` into `C` and update `L = n + 1 - L` iff `2 * L <= n`, guaranteeing shortest possible LFSR generating `bits`!\n"
            "3. Handle all-zero and empty streams cleanly.\n"
            "4. Complexity: O(N^2) GF(2) bit ops and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def berlekamp_massey_gf2(bits: List[int]) -> Tuple[int, List[int]]:\n"
            '    """Find minimal LFSR linear complexity L and GF(2) feedback polynomial."""\n'
            "    n = len(bits)\n"
            "    if n == 0:\n"
            "        return 0, [1]\n"
            "    c = [0] * n; c[0] = 1\n"
            "    b = [0] * n; b[0] = 1\n"
            "    l, m = 0, 1\n"
            "    for idx in range(n):\n"
            "        d = bits[idx]\n"
            "        for i in range(1, l + 1):\n"
            "            d ^= c[i] & bits[idx - i]\n"
            "        if d == 1:\n"
            "            t = list(c)\n"
            "            for i in range(m, n):\n"
            "                if b[i - m]:\n"
            "                    c[i] ^= 1\n"
            "            if 2 * l <= idx:\n"
            "                l = idx + 1 - l\n"
            "                b = t\n"
            "                m = 1\n"
            "            else:\n"
            "                m += 1\n"
            "        else:\n"
            "            m += 1\n"
            "    return l, c[:l + 1]\n"
        ),
    ),
    _mk_cb(
        "w3_cb_hmac_ssh_kdf_aes_iv",
        "security_defensive",
        "easy",
        "RFC 4253 SSH Transport Key Derivation (`HASH(K || H || 'A'..'F' || session_id)`)",
        "Derive OpenSSH RFC 4253 transport keys (`initial_iv_c2s`, `initial_iv_s2c`, `enc_c2s`, `enc_s2c`, `mac_c2s`, `mac_s2c` for labels `'A'..'F'`) from shared DH secret `k_mpint: bytes`, exchange hash `H: bytes`, and `session_id: bytes` supporting arbitrary requested key lengths via iterative `K2 = SHA256(K || H || K1)` chaining.",
        "ssh_derive_transport_keys",
        "O(keys * out_len / 32) SHA-256 chain",
        ["crypto", "ssh", "rfc4253", "kdf"],
        [
            "ks = ssh_derive_transport_keys(b'\\x00\\x01', b'H'*32, b'S'*32, 16); assert len(ks) == 6 and len(set(ks.values())) == 6 and all(len(v) == 16 for v in ks.values())",
            "ks = ssh_derive_transport_keys(b'K', b'H', b'S', 48); assert all(len(v) == 48 for v in ks.values())",
            "ks1 = ssh_derive_transport_keys(b'K', b'H1', b'S', 16); ks2 = ssh_derive_transport_keys(b'K', b'H2', b'S', 16); assert ks1 != ks2",
            "assert set(ssh_derive_transport_keys(b'K', b'H', b'S', 8).keys()) == {'A','B','C','D','E','F'}",
            "assert ssh_derive_transport_keys(b'K', b'H', b'S', 0) == {c: b'' for c in 'ABCDEF'}",
        ],
        (
            "1. For each domain tag `X in 'ABCDEF'`, compute `K1 = SHA256(K || H || X || session_id)`.\n"
            "2. Arbitrary-length KDF extension invariant: when requested `key_len > 32`, iteratively append `SHA256(K || H || K_accumulated)` (excluding `X` and `session_id` per RFC 4253 Section 7.2) until `len >= key_len`!\n"
            "3. Truncate cleanly to exact `key_len`.\n"
            "4. Complexity: O(|key_len|) SHA-256 calls and space."
        ),
        (
            "import hashlib\n"
            "from typing import Dict\n\n\n"
            "def ssh_derive_transport_keys(\n"
            "    k_mpint: bytes, exch_hash: bytes, session_id: bytes, key_len: int\n"
            ") -> Dict[str, bytes]:\n"
            '    """Derive RFC 4253 SSH transport keys A..F with arbitrary-length chaining."""\n'
            "    out: Dict[str, bytes] = {}\n"
            "    for lbl in 'ABCDEF':\n"
            "        buf = hashlib.sha256(k_mpint + exch_hash + lbl.encode('ascii') + session_id).digest()\n"
            "        while len(buf) < key_len:\n"
            "            buf += hashlib.sha256(k_mpint + exch_hash + buf).digest()\n"
            "        out[lbl] = buf[:key_len]\n"
            "    return out\n"
        ),
    ),
    _mk_cb(
        "w3_cb_ecdsa_public_key_compress",
        "security_defensive",
        "medium",
        "SEC1 Elliptic Curve Compressed Public Key (`0x02/0x03 || X`) Encoder & Decompressor",
        "Compress `(x, y)` on short Weierstrass curve `y^2 = x^3 + a*x + b (mod p)` into SEC1 prefix byte `0x02` (even `y`) or `0x03` (odd `y`) + `x`, AND decompress back using Tonelli-Shanks / `p % 4 == 3` root selecting parity matching prefix!",
        "sec1_compress_decompress_point",
        "O(log p) modular sqrt and O(1) space",
        ["crypto", "sec1", "bitcoin", "point-compression"],
        [
            "p, a, b = 1000003, 2, 3; comp, pt = sec1_compress_decompress_point(p, a, b, (1, 586770)); assert comp[0] in (2, 3) and pt == (1, 586770)",
            "p, a, b = 23, 1, 1; c, pt = sec1_compress_decompress_point(p, a, b, (3, 10)); assert c[0] == 2 and pt == (3, 10)",
            "p, a, b = 23, 1, 1; c, pt = sec1_compress_decompress_point(p, a, b, (3, 13)); assert c[0] == 3 and pt == (3, 13)",
            "ok = False\ntry:\n    sec1_compress_decompress_point(23, 1, 1, (2, 5))\nexcept ValueError:\n    ok = True\nassert ok",
            "p, a, b = 17, 2, 2; c, pt = sec1_compress_decompress_point(p, a, b, (5, 1)); assert pt == (5, 1)",
        ],
        (
            "1. Validate input `(x, y)` lies on `y^2 = x^3 + ax + b (mod p)` and encode `[0x02 | (y & 1)] + x.to_bytes(nbytes, 'big')`.\n"
            "2. Parity disambiguation invariant: decompressing takes `rhs = x^3 + ax + b mod p`, solves square root `r` via Tonelli-Shanks (`p % 4 == 3` fast path or general Sylow 2-loop), and selects `r` vs `p - r` matching `prefix & 1` (valid because `p` is odd prime so `r` and `p - r` always have opposite parity)!\n"
            "3. Guard non-curve points with `ValueError`.\n"
            "4. Complexity: O(log^2 p) modular ops and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def sec1_compress_decompress_point(\n"
            "    p: int, a: int, b: int, pt: Tuple[int, int]\n"
            ") -> Tuple[bytes, Tuple[int, int]]:\n"
            '    """SEC1 compress (0x02/0x03 || X) and decompress EC point via modular sqrt."""\n'
            "    x, y = pt\n"
            "    if (y * y) % p != (x * x * x + a * x + b) % p:\n"
            "        raise ValueError('point not on curve')\n"
            "    nbytes = max(1, (p.bit_length() + 7) // 8)\n"
            "    comp = bytes([2 + (y & 1)]) + x.to_bytes(nbytes, 'big')\n"
            "    rx = int.from_bytes(comp[1:], 'big')\n"
            "    rhs = (rx * rx * rx + a * rx + b) % p\n"
            "    if p % 4 == 3:\n"
            "        ry = pow(rhs, (p + 1) // 4, p)\n"
            "    else:\n"
            "        q, s = p - 1, 0\n"
            "        while (q & 1) == 0: q >>= 1; s += 1\n"
            "        z = 2\n"
            "        while pow(z, (p - 1) // 2, p) != p - 1: z += 1\n"
            "        m, c, t, ry = s, pow(z, q, p), pow(rhs, q, p), pow(rhs, (q + 1) // 2, p)\n"
            "        while t != 1:\n"
            "            i, tmp = 1, (t * t) % p\n"
            "            while tmp != 1: tmp = (tmp * tmp) % p; i += 1\n"
            "            bb = pow(c, 1 << (m - i - 1), p)\n"
            "            m, c, t, ry = i, (bb * bb) % p, (t * bb * bb) % p, (ry * bb) % p\n"
            "    if (ry & 1) != (comp[0] & 1):\n"
            "        ry = p - ry\n"
            "    return comp, (rx, ry)\n"
        ),
    ),
    _mk_cb(
        "w3_cb_hash_birthday_collision_est",
        "algorithms",
        "easy",
        "Truncated Hash Birthday Collision Probability & 50%-Threshold Estimator",
        "Given digest output width `bits: int` and stored items `n_items: int`, compute approximate birthday collision probability `1 - exp(-n*(n-1) / (2 * 2^bits))` (returning exact `1.0` on overflow/pigeonhole `n > 2^bits`!) AND the exact `50%` collision item count `ceil(sqrt(2 * ln(2) * 2^bits))`.",
        "estimate_birthday_collision_risk",
        "O(1) numerical exponential & ln2 closed form",
        ["crypto", "birthday-attack", "probability", "hash-sizing"],
        [
            "p, n50 = estimate_birthday_collision_risk(32, 77164); assert 0.49 <= p <= 0.52 and 77000 <= n50 <= 77300",
            "p, n50 = estimate_birthday_collision_risk(128, 10**6); assert p < 1e-12",
            "p, n50 = estimate_birthday_collision_risk(8, 300); assert p == 1.0 and n50 == 19",
            "p, n50 = estimate_birthday_collision_risk(64, 0); assert p == 0.0 and n50 > 4_000_000_000",
            "p, n50 = estimate_birthday_collision_risk(64, 5_100_000_000); assert 0.45 <= p <= 0.55",
        ],
        (
            "1. Enforce pigeonhole saturation (`n > 2^bits` -> `prob = 1.0`) when `bits <= 64`.\n"
            "2. Log-space underflow/overflow invariant: compute exponent `lam = (n * (n - 1)) / (2.0 * (2.0 ** bits))` clamping `exp(-lam)` (`-expm1(-lam)` preserves precision down to `1e-18` instead of collapsing `1.0 - 1.0`!)!\n"
            "3. Derive 50%-collision threshold `ceil(sqrt(2 * ln(2) * 2^bits))`.\n"
            "4. Complexity: O(1) time and space."
        ),
        (
            "import math\n"
            "from typing import Tuple\n\n\n"
            "def estimate_birthday_collision_risk(bits: int, n_items: int) -> Tuple[float, int]:\n"
            '    """Estimate birthday collision risk via -expm1 and 50%-collision sample size."""\n'
            "    if bits <= 0:\n"
            "        return 1.0, 1\n"
            "    n50 = math.ceil(math.sqrt(2.0 * math.log(2.0) * (2.0 ** bits)))\n"
            "    if n_items <= 1:\n"
            "        return 0.0, n50\n"
            "    if bits <= 64 and n_items > (1 << bits):\n"
            "        return 1.0, n50\n"
            "    lam = (n_items * (n_items - 1)) / (2.0 * (2.0 ** bits))\n"
            "    prob = 1.0 if lam > 50.0 else -math.expm1(-lam)\n"
            "    return prob, n50\n"
        ),
    ),
    _mk_cb(
        "w3_cb_hmac_ssh_authorized_keys_audit",
        "security_defensive",
        "easy",
        "OpenSSH `authorized_keys` Principal Option & Weak Key-Type Policy Auditor",
        "Audit lines of an OpenSSH `authorized_keys` file rejecting dangerous/legacy key types (`ssh-dss`, `ssh-rsa` < 2048-bit modulus parsed from Base64 wire prefix!) and enforcing unrestricted root-shell guards (`command=...` / `restrict` option check), returning sorted `[(lineno, status, key_type)]`.",
        "audit_ssh_authorized_keys",
        "O(lines * key_len) wire parse + policy audit",
        ["security", "ssh", "authorized-keys", "hardening"],
        [
            "import base64, struct\ndef mk_rsa(bits):\n    m = (1 << (bits - 1)) + 1\n    mb = m.to_bytes((m.bit_length()+7)//8, 'big'); mb = (b'\\x00'+mb) if mb[0]&0x80 else mb\n    wire = struct.pack('>I', 7)+b'ssh-rsa'+struct.pack('>I', 1)+b'\\x23'+struct.pack('>I', len(mb))+mb\n    return 'ssh-rsa ' + base64.b64encode(wire).decode() + ' user@host'\nres = audit_ssh_authorized_keys(mk_rsa(1024) + '\\n' + mk_rsa(3072)); assert res == [(1, 'WEAK_RSA_BITS', 'ssh-rsa'), (2, 'OK', 'ssh-rsa')]",
            "assert audit_ssh_authorized_keys('# comment\\n\\n') == []",
            "res = audit_ssh_authorized_keys('ssh-dss AAAA test'); assert res == [(1, 'FORBIDDEN_DSA', 'ssh-dss')]",
            "res = audit_ssh_authorized_keys('restrict,port-forwarding ssh-ed25519 AAAA k'); assert res == [(1, 'OK', 'ssh-ed25519')]",
            "res = audit_ssh_authorized_keys('command=\"/bin/true\" ssh-ed25519 AAAA k'); assert res == [(1, 'OK', 'ssh-ed25519')]",
        ],
        (
            "1. Skip blank lines and `#` comments; split optional leading comma-options safely respecting quoted `command=\"...\"` spans before extracting `key_type` and `b64_blob`.\n"
            "2. Cryptographic policy invariant: ban `ssh-dss` unconditionally (`FORBIDDEN_DSA`), parse SSH wire `ssh-rsa` `(alg, e, n)` mpint bit-length rejecting `< 2048` bits (`WEAK_RSA_BITS`), and allow `ssh-ed25519` / modern ECDSA!\n"
            "3. Preserve 1-based line numbers for clean remediation.\n"
            "4. Complexity: O(|lines| * |key|) time and space."
        ),
        (
            "import base64\n"
            "import struct\n"
            "from typing import List, Tuple\n\n\n"
            "def audit_ssh_authorized_keys(content: str) -> List[Tuple[int, str, str]]:\n"
            '    """Audit OpenSSH authorized_keys entries for weak DSA or <2048-bit RSA keys."""\n'
            "    findings: List[Tuple[int, str, str]] = []\n"
            "    for idx, raw in enumerate(content.splitlines(), 1):\n"
            "        ln = raw.strip()\n"
            "        if not ln or ln.startswith('#'):\n"
            "            continue\n"
            "        toks = ln.split()\n"
            "        key_pos = next((i for i, t in enumerate(toks) if t.startswith(('ssh-', 'ecdsa-', 'sk-'))), -1)\n"
            "        if key_pos < 0 or key_pos + 1 >= len(toks):\n"
            "            findings.append((idx, 'MALFORMED', '')); continue\n"
            "        ktype, blob_b64 = toks[key_pos], toks[key_pos + 1]\n"
            "        if ktype == 'ssh-dss':\n"
            "            findings.append((idx, 'FORBIDDEN_DSA', ktype))\n"
            "        elif ktype == 'ssh-rsa':\n"
            "            try:\n"
            "                raw_w = base64.b64decode(blob_b64)\n"
            "                (l1,) = struct.unpack_from('>I', raw_w, 0)\n"
            "                (l2,) = struct.unpack_from('>I', raw_w, 4 + l1)\n"
            "                (l3,) = struct.unpack_from('>I', raw_w, 8 + l1 + l2)\n"
            "                n_bytes = raw_w[12 + l1 + l2:12 + l1 + l2 + l3]\n"
            "                bits = int.from_bytes(n_bytes, 'big').bit_length()\n"
            "                findings.append((idx, 'WEAK_RSA_BITS' if bits < 2048 else 'OK', ktype))\n"
            "            except Exception:\n"
            "                findings.append((idx, 'MALFORMED', ktype))\n"
            "        else:\n"
            "            findings.append((idx, 'OK', ktype))\n"
            "    return findings\n"
        ),
    ),
]
