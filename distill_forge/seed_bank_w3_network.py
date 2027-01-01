"""Wave-3 Deep Expansion: Network Protocols, Wire Codecs & State Machines (24+ tasks)."""

from __future__ import annotations

from typing import Any


def _mk_n(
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


W3_NETWORK_SEEDS: list[dict[str, Any]] = [
    _mk_n(
        "w3_net_http11_chunked_decoder",
        "parsing_compilers",
        "medium",
        "RFC 9112 HTTP/1.1 `Transfer-Encoding: chunked` Wire Frame Decoder",
        "Implement `decode_http_chunked(raw: bytes) -> tuple[bytes, dict[str, str]]` parsing hex chunk sizes (stripping optional `;chunk-ext` parameters), exact chunk bytes + CRLF, zero-length terminator, optional trailing headers, and raising `ValueError` on malformed framing or size mismatch.",
        "decode_http_chunked",
        "O(N) zero-copy slice framing and O(N) space",
        ["network", "http11", "chunked-encoding", "rfc9112"],
        [
            "body, tr = decode_http_chunked(b'5;ext=1\\r\\nhello\\r\\n6\\r\\n world\\r\\n0\\r\\nX-Check: ok\\r\\n\\r\\n')\nassert body == b'hello world' and tr == {'x-check': 'ok'}",
            "assert decode_http_chunked(b'0\\r\\n\\r\\n') == (b'', {})",
            "ok = False\ntry:\n    decode_http_chunked(b'5\\r\\nhi\\r\\n0\\r\\n\\r\\n')\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    decode_http_chunked(b'3\\r\\nabcXY0\\r\\n\\r\\n')\nexcept ValueError:\n    ok = True\nassert ok",
            "body, tr = decode_http_chunked(b'a\\r\\n0123456789\\r\\n0\\r\\n\\r\\n'); assert body == b'0123456789' and tr == {}",
        ],
        (
            "1. Scan `raw` sequentially locating `\\r\\n` line delimiters for each chunk size header.\n"
            "2. Request-smuggling defense invariant: strip `;` extensions before `int(size_hex, 16)`, verify `size >= 0`, slice exact `size` payload bytes AND enforce trailing `\\r\\n` strictly before advancing, halting cleanly only on `size == 0` followed by trailers + empty line!\n"
            "3. Lowercase trailer field names cleanly.\n"
            "4. Complexity: O(|raw|) time and space."
        ),
        (
            "from typing import Dict, Tuple\n\n\n"
            "def decode_http_chunked(raw: bytes) -> Tuple[bytes, Dict[str, str]]:\n"
            '    """Decode RFC 9112 HTTP/1.1 chunked body and trailers strictly."""\n'
            "    pos = 0\n"
            "    out = bytearray()\n"
            "    while True:\n"
            "        crlf = raw.find(b'\\r\\n', pos)\n"
            "        if crlf < 0:\n"
            "            raise ValueError('missing chunk size CRLF')\n"
            "        size_tok = raw[pos:crlf].split(b';', 1)[0].strip()\n"
            "        if not size_tok:\n"
            "            raise ValueError('empty chunk size')\n"
            "        sz = int(size_tok, 16)\n"
            "        pos = crlf + 2\n"
            "        if sz == 0:\n"
            "            break\n"
            "        if pos + sz + 2 > len(raw) or raw[pos + sz : pos + sz + 2] != b'\\r\\n':\n"
            "            raise ValueError('truncated chunk or missing trailing CRLF')\n"
            "        out.extend(raw[pos : pos + sz])\n"
            "        pos += sz + 2\n"
            "    trailers: Dict[str, str] = {}\n"
            "    while True:\n"
            "        crlf = raw.find(b'\\r\\n', pos)\n"
            "        if crlf < 0:\n"
            "            raise ValueError('missing trailer terminator')\n"
            "        line = raw[pos:crlf]\n"
            "        pos = crlf + 2\n"
            "        if not line:\n"
            "            break\n"
            "        if b':' not in line:\n"
            "            raise ValueError('malformed trailer header')\n"
            "        k, v = line.decode('latin-1').split(':', 1)\n"
            "        trailers[k.strip().lower()] = v.strip()\n"
            "    return bytes(out), trailers\n"
        ),
    ),
    _mk_n(
        "w3_net_websocket_frame_rfc6455",
        "parsing_compilers",
        "medium",
        "RFC 6455 WebSocket Binary Frame Encoder & Unmasking Decoder",
        "Implement `encode_ws_frame(opcode: int, payload: bytes, mask_key: bytes | None = None, fin: bool = True) -> bytes` and `decode_ws_frame(raw: bytes) -> tuple[bool, int, bytes, int]` supporting 7-bit, 16-bit (`126`), and 64-bit (`127`) lengths plus 4-byte XOR client masking, returning `(fin, opcode, unmasked_payload, bytes_consumed)`.",
        "decode_ws_frame",
        "O(|payload|) XOR mask/unmask and O(|payload|) space",
        ["network", "websocket", "rfc6455", "wire-protocol"],
        [
            "f = encode_ws_frame(1, b'hello', mask_key=b'\\x12\\x34\\x56\\x78')\nassert decode_ws_frame(f) == (True, 1, b'hello', len(f))",
            "big = b'A' * 300\nf = encode_ws_frame(2, big, fin=False)\nassert decode_ws_frame(f) == (False, 2, big, len(f))",
            "huge = b'B' * 66000\nf = encode_ws_frame(2, huge, mask_key=b'\\xaa\\xbb\\xcc\\xdd')\nassert decode_ws_frame(f) == (True, 2, huge, len(f))",
            "assert decode_ws_frame(encode_ws_frame(9, b'')) == (True, 9, b'', 2)",
            "ok = False\ntry:\n    decode_ws_frame(b'\\x81\\x05abc')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Pack byte 0 `(fin << 7) | opcode` and byte 1 `(masked << 7) | len_code` selecting `0..125`, `126` (`>H`), or `127` (`>Q`).\n"
            "2. Masking-involution invariant: XORing payload byte `i` with `mask_key[i & 3]` on both client-encode and server-decode recovers exact cleartext while preserving `(bytes_consumed)` for streaming TCP frame boundaries!\n"
            "3. Guard truncated headers or truncated payload with `ValueError`.\n"
            "4. Complexity: O(|payload|) time and space."
        ),
        (
            "import struct\n"
            "from typing import Optional, Tuple\n\n\n"
            "def encode_ws_frame(\n"
            "    opcode: int, payload: bytes, mask_key: Optional[bytes] = None, fin: bool = True\n"
            ") -> bytes:\n"
            '    """Encode an RFC 6455 WebSocket frame with optional 4-byte XOR client mask."""\n'
            "    b0 = (0x80 if fin else 0) | (opcode & 0x0F)\n"
            "    n = len(payload)\n"
            "    mbit = 0x80 if mask_key is not None else 0\n"
            "    hdr = bytearray([b0])\n"
            "    if n < 126:\n"
            "        hdr.append(mbit | n)\n"
            "    elif n <= 0xFFFF:\n"
            "        hdr.append(mbit | 126)\n"
            "        hdr.extend(struct.pack('>H', n))\n"
            "    else:\n"
            "        hdr.append(mbit | 127)\n"
            "        hdr.extend(struct.pack('>Q', n))\n"
            "    if mask_key is not None:\n"
            "        if len(mask_key) != 4:\n"
            "            raise ValueError('mask_key must be 4 bytes')\n"
            "        hdr.extend(mask_key)\n"
            "        body = bytes(b ^ mask_key[i & 3] for i, b in enumerate(payload))\n"
            "        return bytes(hdr) + body\n"
            "    return bytes(hdr) + payload\n\n\n"
            "def decode_ws_frame(raw: bytes) -> Tuple[bool, int, bytes, int]:\n"
            '    """Decode an RFC 6455 WebSocket frame returning (fin, opcode, payload, consumed)."""\n'
            "    if len(raw) < 2:\n"
            "        raise ValueError('truncated ws header')\n"
            "    fin = bool(raw[0] & 0x80)\n"
            "    opcode = raw[0] & 0x0F\n"
            "    masked = bool(raw[1] & 0x80)\n"
            "    plen = raw[1] & 0x7F\n"
            "    pos = 2\n"
            "    if plen == 126:\n"
            "        if pos + 2 > len(raw):\n"
            "            raise ValueError('truncated 16-bit length')\n"
            "        plen = struct.unpack_from('>H', raw, pos)[0]\n"
            "        pos += 2\n"
            "    elif plen == 127:\n"
            "        if pos + 8 > len(raw):\n"
            "            raise ValueError('truncated 64-bit length')\n"
            "        plen = struct.unpack_from('>Q', raw, pos)[0]\n"
            "        pos += 8\n"
            "    mask_key = b''\n"
            "    if masked:\n"
            "        if pos + 4 > len(raw):\n"
            "            raise ValueError('truncated ws mask')\n"
            "        mask_key = raw[pos : pos + 4]\n"
            "        pos += 4\n"
            "    if pos + plen > len(raw):\n"
            "        raise ValueError('truncated ws payload')\n"
            "    body = raw[pos : pos + plen]\n"
            "    if masked:\n"
            "        body = bytes(b ^ mask_key[i & 3] for i, b in enumerate(body))\n"
            "    return fin, opcode, body, pos + plen\n"
        ),
    ),
    _mk_n(
        "w3_net_cidr_lpm_radix_router",
        "systems_design",
        "medium",
        "IPv4 Binary Radix Trie Longest-Prefix-Match (`LPM`) Routing Table",
        "Implement `IPv4LPMRouter` inserting `(cidr_str, next_hop)` prefixes into a 32-level binary radix trie (`0` left, `1` right) and resolving `lookup(ip_str) -> str | None` in `O(32)` time selecting the longest matching prefix.",
        "IPv4LPMRouter",
        "O(32) insert & lookup and O(N * 32) trie space",
        ["network", "cidr", "longest-prefix-match", "radix-trie"],
        [
            "r = IPv4LPMRouter(); r.insert('0.0.0.0/0', 'gw0'); r.insert('10.0.0.0/8', 'gw10'); r.insert('10.20.0.0/16', 'gw10_20')\nassert r.lookup('10.20.1.5') == 'gw10_20' and r.lookup('10.99.1.1') == 'gw10' and r.lookup('8.8.8.8') == 'gw0'",
            "r = IPv4LPMRouter(); assert r.lookup('1.2.3.4') is None",
            "r = IPv4LPMRouter(); r.insert('192.168.1.42/32', 'host'); r.insert('192.168.1.0/24', 'lan'); assert r.lookup('192.168.1.42') == 'host' and r.lookup('192.168.1.43') == 'lan'",
            "r = IPv4LPMRouter(); r.insert('10.0.0.0/8', 'old'); r.insert('10.0.0.0/8', 'new'); assert r.lookup('10.1.2.3') == 'new'",
            "r = IPv4LPMRouter(); r.insert('172.16.0.0/12', 'priv'); assert r.lookup('172.31.255.255') == 'priv' and r.lookup('172.32.0.1') is None",
        ],
        (
            "1. Parse `ipaddress.IPv4Network(cidr, strict=False)` and `IPv4Address(ip)` to 32-bit unsigned integers.\n"
            "2. Most-specific-match trie invariant: descend MSB-first from bit `31` down across `prefixlen` steps recording `nh` on the terminal node; during `lookup(ip)`, update `best = node.nh` whenever `node.nh is not None` along all `0..32` bits so `/32` naturally overrides `/24`, `/16`, `/8`, and `/0` in constant `<= 32` steps!\n"
            "3. Handle empty routing tables returning `None`.\n"
            "4. Complexity: O(32) time per insert/lookup."
        ),
        (
            "import ipaddress\n"
            "from typing import Optional\n\n\n"
            "class _TrieNode:\n"
            "    def __init__(self) -> None:\n"
            "        self.ch: list[Optional['_TrieNode']] = [None, None]\n"
            "        self.nh: Optional[str] = None\n\n\n"
            "class IPv4LPMRouter:\n"
            '    """32-bit binary trie performing O(1)/O(32) IPv4 Longest-Prefix-Match routing."""\n\n'
            "    def __init__(self) -> None:\n"
            "        self.root = _TrieNode()\n\n"
            "    def insert(self, cidr: str, next_hop: str) -> None:\n"
            "        net = ipaddress.IPv4Network(cidr, strict=False)\n"
            "        addr = int(net.network_address)\n"
            "        cur = self.root\n"
            "        for i in range(net.prefixlen):\n"
            "            bit = (addr >> (31 - i)) & 1\n"
            "            if cur.ch[bit] is None:\n"
            "                cur.ch[bit] = _TrieNode()\n"
            "            cur = cur.ch[bit]  # type: ignore[assignment]\n"
            "        cur.nh = next_hop\n\n"
            "    def lookup(self, ip: str) -> Optional[str]:\n"
            "        addr = int(ipaddress.IPv4Address(ip))\n"
            "        cur: Optional[_TrieNode] = self.root\n"
            "        best: Optional[str] = None\n"
            "        for i in range(32):\n"
            "            if cur is None:\n"
            "                break\n"
            "            if cur.nh is not None:\n"
            "                best = cur.nh\n"
            "            bit = (addr >> (31 - i)) & 1\n"
            "            cur = cur.ch[bit]\n"
            "        if cur is not None and cur.nh is not None:\n"
            "            best = cur.nh\n"
            "        return best\n"
        ),
    ),
    _mk_n(
        "w3_net_resp_redis_codec",
        "parsing_compilers",
        "medium",
        "Redis RESP2 Wire Protocol Encoder & Streaming Frame Parser (`+`, `-`, `:`, `$`, `*`)",
        "Implement `encode_resp2(val)` and `decode_resp2(buf: bytes) -> tuple[Any, int]` handling Simple String (`+`), Error (`-` -> `( 'ERR', msg )`), Integer (`:`), Bulk String (`$` including `$-1` -> `None`), and nested Arrays (`*` including `*-1` -> `None`), returning `(parsed_value, bytes_consumed)`.",
        "decode_resp2",
        "O(|buf|) single-pass framing and O(|buf|) space",
        ["network", "redis", "resp2", "wire-protocol"],
        [
            "raw = encode_resp2(['SET', 'mykey', 'hello\\r\\nworld'])\nassert decode_resp2(raw) == (['SET', 'mykey', 'hello\\r\\nworld'], len(raw))",
            "assert decode_resp2(b'$-1\\r\\n') == (None, 5) and decode_resp2(b':42\\r\\n') == (42, 5)",
            "assert decode_resp2(b'+OK\\r\\n-ERR bad\\r\\n') == ('OK', 5)",
            "raw = encode_resp2([1, None, ['nested', -7]]); assert decode_resp2(raw) == ([1, None, ['nested', -7]], len(raw))",
            "ok = False\ntry:\n    decode_resp2(b'$5\\r\\nhi\\r\\n')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Parse prefix byte (`+`, `-`, `:`, `$`, `*`) and scan up to `\\r\\n`.\n"
            "2. Binary-safe bulk-length invariant: read exact `n` payload bytes for `$n\\r\\n...\\r\\n` ignoring embedded `\\r\\n` inside string contents (preventing delimiter confusion!), and check trailing `\\r\\n` while preserving `bytes_consumed` for pipelined streams!\n"
            "3. Distinguish `$-1` / `*-1` nulls cleanly and raise `ValueError` on truncation.\n"
            "4. Complexity: O(|buf|) time and space."
        ),
        (
            "from typing import Any, Tuple\n\n\n"
            "def encode_resp2(val: Any) -> bytes:\n"
            '    """Encode Python values (int, str, None, list) into Redis RESP2 wire bytes."""\n'
            "    if val is None:\n"
            "        return b'$-1\\r\\n'\n"
            "    if isinstance(val, int) and not isinstance(val, bool):\n"
            "        return f':{val}\\r\\n'.encode('ascii')\n"
            "    if isinstance(val, str):\n"
            "        b = val.encode('utf-8')\n"
            "        return f'${len(b)}\\r\\n'.encode('ascii') + b + b'\\r\\n'\n"
            "    if isinstance(val, list):\n"
            "        return f'*{len(val)}\\r\\n'.encode('ascii') + b''.join(encode_resp2(x) for x in val)\n"
            "    raise TypeError(f'unsupported RESP2 type: {type(val)}')\n\n\n"
            "def decode_resp2(buf: bytes) -> Tuple[Any, int]:\n"
            '    """Decode one pipelined RESP2 frame returning (value, bytes_consumed)."""\n'
            "    def parse_at(pos: int) -> Tuple[Any, int]:\n"
            "        if pos >= len(buf):\n"
            "            raise ValueError('empty RESP frame')\n"
            "        tag = chr(buf[pos])\n"
            "        crlf = buf.find(b'\\r\\n', pos + 1)\n"
            "        if crlf < 0:\n"
            "            raise ValueError('missing CRLF')\n"
            "        head = buf[pos + 1 : crlf].decode('utf-8')\n"
            "        nxt = crlf + 2\n"
            "        if tag == '+':\n"
            "            return head, nxt\n"
            "        if tag == '-':\n"
            "            return ('ERR', head), nxt\n"
            "        if tag == ':':\n"
            "            return int(head), nxt\n"
            "        if tag == '$':\n"
            "            n = int(head)\n"
            "            if n == -1:\n"
            "                return None, nxt\n"
            "            if nxt + n + 2 > len(buf) or buf[nxt + n : nxt + n + 2] != b'\\r\\n':\n"
            "                raise ValueError('truncated bulk string')\n"
            "            return buf[nxt : nxt + n].decode('utf-8'), nxt + n + 2\n"
            "        if tag == '*':\n"
            "            cnt = int(head)\n"
            "            if cnt == -1:\n"
            "                return None, nxt\n"
            "            arr = []\n"
            "            for _ in range(cnt):\n"
            "                el, nxt = parse_at(nxt)\n"
            "                arr.append(el)\n"
            "            return arr, nxt\n"
            "        raise ValueError(f'unknown RESP tag {tag!r}')\n"
            "    return parse_at(0)\n"
        ),
    ),
    _mk_n(
        "w3_net_tcp_sack_reassembly",
        "systems_design",
        "medium",
        "TCP Out-of-Order Byte-Stream Reassembler & Contiguous `RCV.NXT` Advancer",
        "Implement `TCPRecvBuffer(init_seq: int = 0)` buffering arbitrary overlapping/out-of-order `(seq, payload)` segments, advancing contiguous `rcv_nxt`, emitting newly contiguous readable bytes from `read_contiguous()`, and reporting sorted disjoint SACK blocks `[(start_seq, end_seq)]` above `rcv_nxt`!",
        "TCPRecvBuffer",
        "O(K log K) SACK interval merge and O(B) space",
        ["network", "tcp", "sack", "stream-reassembly"],
        [
            "b = TCPRecvBuffer(100); b.push(105, b'world'); assert b.read_contiguous() == b'' and b.sack_blocks() == [(105, 110)]\nb.push(100, b'hello'); assert b.read_contiguous() == b'helloworld' and b.rcv_nxt == 110 and b.sack_blocks() == []",
            "b = TCPRecvBuffer(0); b.push(2, b'cd'); b.push(0, b'abcdef'); assert b.read_contiguous() == b'abcdef' and b.rcv_nxt == 6",
            "b = TCPRecvBuffer(10); b.push(5, b'old'); assert b.read_contiguous() == b'' and b.rcv_nxt == 10",
            "b = TCPRecvBuffer(0); b.push(10, b'xx'); b.push(12, b'yy'); assert b.sack_blocks() == [(10, 14)]",
            "b = TCPRecvBuffer(0); b.push(0, b''); assert b.read_contiguous() == b'' and b.rcv_nxt == 0",
        ],
        (
            "1. Store non-empty future byte spans into a byte map `buf[seq_idx] = byte` (trimmed below `rcv_nxt`).\n"
            "2. Cumulative ACK & SACK invariant: advance `rcv_nxt` greedily across contiguous stored sequence offsets into an emit buffer, then scan remaining sorted buffered offsets above `rcv_nxt` to merge contiguous runs into canonical `[start, end)` SACK blocks!\n"
            "3. Trim already-acknowledged retransmissions safely.\n"
            "4. Complexity: O(|seg| + K log K) per step."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "class TCPRecvBuffer:\n"
            '    """TCP receive buffer handling overlapping out-of-order segments and SACK blocks."""\n\n'
            "    def __init__(self, init_seq: int = 0) -> None:\n"
            "        self.rcv_nxt = init_seq\n"
            "        self._ooo: Dict[int, int] = {}\n"
            "        self._ready = bytearray()\n\n"
            "    def push(self, seq: int, data: bytes) -> None:\n"
            "        for off, b in enumerate(data):\n"
            "            s = seq + off\n"
            "            if s >= self.rcv_nxt and s not in self._ooo:\n"
            "                self._ooo[s] = b\n"
            "        while self.rcv_nxt in self._ooo:\n"
            "            self._ready.append(self._ooo.pop(self.rcv_nxt))\n"
            "            self.rcv_nxt += 1\n\n"
            "    def read_contiguous(self) -> bytes:\n"
            "        out = bytes(self._ready)\n"
            "        self._ready.clear()\n"
            "        return out\n\n"
            "    def sack_blocks(self) -> List[Tuple[int, int]]:\n"
            "        if not self._ooo:\n"
            "            return []\n"
            "        keys = sorted(self._ooo.keys())\n"
            "        blocks: List[Tuple[int, int]] = []\n"
            "        s = e = keys[0]\n"
            "        for k in keys[1:]:\n"
            "            if k == e + 1:\n"
            "                e = k\n"
            "            else:\n"
            "                blocks.append((s, e + 1))\n"
            "                s = e = k\n"
            "        blocks.append((s, e + 1))\n"
            "        return blocks\n"
        ),
    ),
    _mk_n(
        "w3_net_tcp_reno_congestion_fsm",
        "systems_design",
        "medium",
        "TCP Reno Congestion Control State Machine (`Slow Start`, `Congestion Avoidance`, `Fast Recovery`)",
        "Simulate TCP Reno `cwnd` and `ssthresh` over packet events (`'ACK'`, `'DUP3'`, `'TIMEOUT'`) starting from `(cwnd=1.0, ssthresh=16.0)`: `'ACK'` grows `cwnd += 1` if `cwnd < ssthresh` else `cwnd += 1.0 / cwnd`; `'DUP3'` sets `ssthresh = max(2.0, cwnd / 2)` and `cwnd = ssthresh + 3`; `'TIMEOUT'` resets `ssthresh = max(2.0, cwnd / 2)` and `cwnd = 1.0`.",
        "simulate_tcp_reno",
        "O(E) FSM step loop and O(1) space",
        ["network", "tcp-reno", "congestion-control", "fsm"],
        [
            "cwnd, sst = simulate_tcp_reno(['ACK']*4, init_cwnd=1.0, init_ssthresh=16.0); assert cwnd == 5.0 and sst == 16.0",
            "cwnd, sst = simulate_tcp_reno(['DUP3'], init_cwnd=20.0, init_ssthresh=32.0); assert sst == 10.0 and cwnd == 13.0",
            "cwnd, sst = simulate_tcp_reno(['TIMEOUT'], init_cwnd=12.0, init_ssthresh=16.0); assert sst == 6.0 and cwnd == 1.0",
            "cwnd, sst = simulate_tcp_reno(['ACK', 'ACK'], init_cwnd=16.0, init_ssthresh=16.0); assert 16.1 < cwnd < 16.2",
            "assert simulate_tcp_reno([], 2.0, 8.0) == (2.0, 8.0)",
        ],
        (
            "1. Track float `cwnd` and `ssthresh` across ordered congestion feedback events.\n"
            "2. AIMD & Fast-Recovery invariant: Slow Start doubles window per RTT (`+1` per ACK while `< ssthresh`), Congestion Avoidance grows linearly (`+1/cwnd`), Triple-Dup-ACK halves `ssthresh` while keeping pipe buffered (`ssthresh + 3`), and hard RTO timeout drops `cwnd` back to `1.0`!\n"
            "3. Round final outputs cleanly to 4 decimal places.\n"
            "4. Complexity: O(|events|) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_tcp_reno(\n"
            "    events: List[str], init_cwnd: float = 1.0, init_ssthresh: float = 16.0\n"
            ") -> Tuple[float, float]:\n"
            '    """Simulate TCP Reno cwnd and ssthresh across ACK, DUP3, and TIMEOUT events."""\n'
            "    cwnd = float(init_cwnd)\n"
            "    sst = float(init_ssthresh)\n"
            "    for ev in events:\n"
            "        if ev == 'ACK':\n"
            "            cwnd += 1.0 if cwnd < sst else (1.0 / max(1.0, cwnd))\n"
            "        elif ev == 'DUP3':\n"
            "            sst = max(2.0, cwnd * 0.5)\n"
            "            cwnd = sst + 3.0\n"
            "        elif ev == 'TIMEOUT':\n"
            "            sst = max(2.0, cwnd * 0.5)\n"
            "            cwnd = 1.0\n"
            "    return round(cwnd, 4), round(sst, 4)\n"
        ),
    ),
    _mk_n(
        "w3_net_mqtt_topic_wildcard_match",
        "parsing_compilers",
        "easy",
        "MQTT v5 Topic Filter Wildcard Matcher (`+` Single-Level & `#` Multi-Level)",
        "Implement `mqtt_topic_matches(sub_filter: str, topic: str) -> bool` supporting `+` matching any single `/`-delimited level and trailing `#` matching zero or more trailing levels, while enforcing MQTT §4.7 rules (system `$`-prefixed topics CANNOT match leading `+` or `#`, and `#` must be final!).",
        "mqtt_topic_matches",
        "O(L) level comparison and O(levels) space",
        ["network", "mqtt", "pubsub", "topic-matching"],
        [
            "assert mqtt_topic_matches('sensors/+/temp', 'sensors/room1/temp') is True and mqtt_topic_matches('sensors/+/temp', 'sensors/a/b/temp') is False",
            "assert mqtt_topic_matches('sport/tennis/#', 'sport/tennis') is True and mqtt_topic_matches('sport/tennis/#', 'sport/tennis/player1/ranking') is True",
            "assert mqtt_topic_matches('#', '$SYS/broker/load') is False and mqtt_topic_matches('+/monitor', '$SYS/monitor') is False",
            "assert mqtt_topic_matches('$SYS/#', '$SYS/broker/clients') is True",
            "assert mqtt_topic_matches('a/#/b', 'a/x/b') is False and mqtt_topic_matches('', 'a') is False",
        ],
        (
            "1. Reject empty filter/topic strings and verify `$SYS`-style leading `$` protection (`if topic.startswith('$') and sub_filter[0] in ('+', '#'): return False`).\n"
            "2. Multi-level `#` parent-inclusion invariant: splitting on `'/'`, a trailing `#` matches BOTH child subtrees AND the parent prefix itself (`'a/b/#'` matches `'a/b'` when `f_levels[-1] == '#'` and `len(t_levels) >= len(f_levels) - 1`), while rejecting mid-filter `#`!\n"
            "3. Match intermediate levels strictly allowing `+` as single-segment wildcard.\n"
            "4. Complexity: O(|filter| + |topic|) time."
        ),
        (
            "def mqtt_topic_matches(sub_filter: str, topic: str) -> bool:\n"
            '    """Match MQTT v5 subscription filter (+, #) against concrete topic enforcing $-topic guard."""\n'
            "    if not sub_filter or not topic:\n"
            "        return False\n"
            "    if topic.startswith('$') and sub_filter[0] in ('+', '#'):\n"
            "        return False\n"
            "    f_parts = sub_filter.split('/')\n"
            "    t_parts = topic.split('/')\n"
            "    for idx, fp in enumerate(f_parts):\n"
            "        if '#' in fp and (fp != '#' or idx != len(f_parts) - 1):\n"
            "            return False\n"
            "        if '+' in fp and fp != '+':\n"
            "            return False\n"
            "    if f_parts[-1] == '#':\n"
            "        prefix = f_parts[:-1]\n"
            "        if len(t_parts) < len(prefix):\n"
            "            return False\n"
            "        return all(fp == '+' or fp == tp for fp, tp in zip(prefix, t_parts))\n"
            "    if len(f_parts) != len(t_parts):\n"
            "        return False\n"
            "    return all(fp == '+' or fp == tp for fp, tp in zip(f_parts, t_parts))\n"
        ),
    ),
    _mk_n(
        "w3_net_protobuf_varint_wire",
        "parsing_compilers",
        "medium",
        "Protobuf Binary Wire-Format (`varint`, `bytes`, `fixed64`) Decoder & Field Map",
        "Decode raw Protobuf wire messages into `dict[int, list[Any]]` keyed by `field_number`, handling wire types `0` (unsigned LEB128 varint), `1` (64-bit little-endian int), `2` (length-delimited bytes), and `5` (32-bit little-endian int), plus provide `encode_pb_field(field_num, wire_type, val)`.",
        "decode_protobuf_wire",
        "O(B) linear wire scan and O(B) space",
        ["network", "protobuf", "grpc", "binary-codec"],
        [
            "msg = encode_pb_field(1, 0, 150) + encode_pb_field(2, 2, b'testing') + encode_pb_field(1, 0, 3)\nassert decode_protobuf_wire(msg) == {1: [150, 3], 2: [b'testing']}",
            "msg = encode_pb_field(3, 5, 0x12345678) + encode_pb_field(4, 1, 0x1122334455667788)\nassert decode_protobuf_wire(msg) == {3: [0x12345678], 4: [0x1122334455667788]}",
            "assert decode_protobuf_wire(b'') == {}",
            "ok = False\ntry:\n    decode_protobuf_wire(b'\\x12\\x05abc')\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    decode_protobuf_wire(b'\\x08\\x80')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Read varint tag splitting `field_num = tag >> 3` and `wire_type = tag & 7`.\n"
            "2. Wire-type framing invariant: append repeated field values into `out[field_num]` in arrival order (`0`: LEB128 varint, `1`: `<Q`, `2`: varint len + slice, `5`: `<I`), raising `ValueError` on unknown wire types or truncated streams!\n"
            "3. Guard `field_num <= 0` cleanly.\n"
            "4. Complexity: O(|buf|) time and space."
        ),
        (
            "from collections import defaultdict\n"
            "import struct\n"
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def _enc_uvarint(n: int) -> bytes:\n"
            "    out = bytearray()\n"
            "    while True:\n"
            "        b = n & 0x7F\n"
            "        n >>= 7\n"
            "        out.append(b | 0x80 if n else b)\n"
            "        if not n:\n"
            "            return bytes(out)\n\n\n"
            "def encode_pb_field(field_num: int, wire_type: int, val: Any) -> bytes:\n"
            '    """Encode single Protobuf wire-format field tag and payload."""\n'
            "    tag = _enc_uvarint((field_num << 3) | wire_type)\n"
            "    if wire_type == 0:\n"
            "        return tag + _enc_uvarint(int(val))\n"
            "    if wire_type == 1:\n"
            "        return tag + struct.pack('<Q', int(val))\n"
            "    if wire_type == 2:\n"
            "        b = bytes(val)\n"
            "        return tag + _enc_uvarint(len(b)) + b\n"
            "    if wire_type == 5:\n"
            "        return tag + struct.pack('<I', int(val))\n"
            "    raise ValueError(f'unsupported wire_type {wire_type}')\n\n\n"
            "def decode_protobuf_wire(buf: bytes) -> Dict[int, List[Any]]:\n"
            '    """Decode Protobuf wire stream into {field_num: [values...]}."""\n'
            "    pos = 0\n"
            "    def read_vi() -> int:\n"
            "        nonlocal pos\n"
            "        res = sh = 0\n"
            "        while pos < len(buf):\n"
            "            b = buf[pos]\n"
            "            pos += 1\n"
            "            res |= (b & 0x7F) << sh\n"
            "            if not (b & 0x80):\n"
            "                return res\n"
            "            sh += 7\n"
            "            if sh > 63:\n"
            "                raise ValueError('overlong varint')\n"
            "        raise ValueError('truncated varint')\n"
            "    out: Dict[int, List[Any]] = defaultdict(list)\n"
            "    while pos < len(buf):\n"
            "        tag = read_vi()\n"
            "        fnum, wt = tag >> 3, tag & 7\n"
            "        if fnum <= 0:\n"
            "            raise ValueError('invalid field 0')\n"
            "        if wt == 0:\n"
            "            out[fnum].append(read_vi())\n"
            "        elif wt == 1:\n"
            "            if pos + 8 > len(buf):\n"
            "                raise ValueError('truncated fixed64')\n"
            "            out[fnum].append(struct.unpack_from('<Q', buf, pos)[0])\n"
            "            pos += 8\n"
            "        elif wt == 2:\n"
            "            ln = read_vi()\n"
            "            if pos + ln > len(buf):\n"
            "                raise ValueError('truncated length-delimited')\n"
            "            out[fnum].append(buf[pos : pos + ln])\n"
            "            pos += ln\n"
            "        elif wt == 5:\n"
            "            if pos + 4 > len(buf):\n"
            "                raise ValueError('truncated fixed32')\n"
            "            out[fnum].append(struct.unpack_from('<I', buf, pos)[0])\n"
            "            pos += 4\n"
            "        else:\n"
            "            raise ValueError(f'unsupported wire_type {wt}')\n"
            "    return dict(out)\n"
        ),
    ),
    _mk_n(
        "w3_net_http_header_smuggling_audit",
        "security_defensive",
        "medium",
        "HTTP/1.1 Request-Smuggling & Header Normalization Guard (`CL.TE` / `TE.TE`)",
        "Audit parsed HTTP/1.1 raw headers `lines: list[str]` (`'Key: Value'`) checking RFC 9112 smuggling invariants: reject duplicate conflicting `Content-Length`, ANY simultaneous `Content-Length` + `Transfer-Encoding`, invalid/non-canonical `Transfer-Encoding`, CR/LF injection inside header values, or missing `Host`, returning `(safe, framing_mode_or_reason)`.",
        "audit_http_request_framing",
        "O(H) header pass and O(H) space",
        ["network", "http-smuggling", "rfc9112", "security"],
        [
            "assert audit_http_request_framing(['Host: api.site', 'Content-Length: 12']) == (True, 'cl:12')",
            "assert audit_http_request_framing(['Host: api.site', 'Transfer-Encoding: chunked']) == (True, 'chunked')",
            "assert audit_http_request_framing(['Host: a', 'Content-Length: 5', 'Transfer-Encoding: chunked']) == (False, 'cl_te_conflict')",
            "assert audit_http_request_framing(['Host: a', 'Content-Length: 5', 'Content-Length: 10']) == (False, 'dup_content_length')",
            "assert audit_http_request_framing(['Content-Length: 0']) == (False, 'missing_host')",
        ],
        (
            "1. Reject any header line containing raw `\\r`, `\\n`, `\\x00`, or missing `:` / whitespace in header name.\n"
            "2. RFC 9112 framing mutual-exclusion invariant: disallow simultaneous `Content-Length` AND `Transfer-Encoding` (`CL.TE`/`TE.CL`), disallow multiple distinct `Content-Length` values (`CL.CL`), require exact `'chunked'` when `Transfer-Encoding` is set (`TE.TE` obfuscation!), and require valid single `Host` header!\n"
            "3. Return exact canonical mode (`'chunked'`, `'cl:N'`, `'none'`) when safe.\n"
            "4. Complexity: O(|headers|) time."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def audit_http_request_framing(lines: List[str]) -> Tuple[bool, str]:\n"
            '    """Validate HTTP/1.1 headers against CL.TE, TE.TE, and duplicate Content-Length smuggling."""\n'
            "    cls: List[int] = []\n"
            "    tes: List[str] = []\n"
            "    hosts = 0\n"
            "    for line in lines:\n"
            "        if any(c in line for c in ('\\r', '\\n', '\\x00')) or ':' not in line:\n"
            "            return False, 'malformed_header'\n"
            "        raw_k, raw_v = line.split(':', 1)\n"
            "        if not raw_k or any(ch.isspace() for ch in raw_k):\n"
            "            return False, 'bad_header_name'\n"
            "        k = raw_k.lower()\n"
            "        v = raw_v.strip()\n"
            "        if k == 'host':\n"
            "            hosts += 1\n"
            "        elif k == 'content-length':\n"
            "            if not v.isdigit():\n"
            "                return False, 'bad_content_length'\n"
            "            cls.append(int(v))\n"
            "        elif k == 'transfer-encoding':\n"
            "            tes.append(v.lower())\n"
            "    if hosts != 1:\n"
            "        return False, 'missing_host'\n"
            "    if cls and tes:\n"
            "        return False, 'cl_te_conflict'\n"
            "    if len(set(cls)) > 1:\n"
            "        return False, 'dup_content_length'\n"
            "    if tes:\n"
            "        if tes != ['chunked']:\n"
            "            return False, 'bad_transfer_encoding'\n"
            "        return True, 'chunked'\n"
            "    if cls:\n"
            "        return True, f'cl:{cls[0]}'\n"
            "    return True, 'none'\n"
        ),
    ),
    _mk_n(
        "w3_net_quic_varint_rfc9000",
        "parsing_compilers",
        "easy",
        "RFC 9000 QUIC 62-Bit Variable-Length Integer Codec (`2-bit length prefix`)",
        "Implement QUIC RFC 9000 `encode_quic_varint(n: int) -> bytes` and `decode_quic_varint(buf: bytes) -> tuple[int, int]` using the top 2 bits of byte 0 (`00`->1B max 63, `01`->2B max 16383, `10`->4B max `2^30-1`, `11`->8B max `2^62-1`), returning `(value, bytes_consumed)`.",
        "decode_quic_varint",
        "O(1) big-endian bit-prefix codec",
        ["network", "quic", "varint", "rfc9000"],
        [
            "assert decode_quic_varint(bytes.fromhex('c2197c5eff14e88c')) == (151288809941952652, 8)",
            "assert decode_quic_varint(bytes.fromhex('9d7f3e7d')) == (494878333, 4)",
            "assert decode_quic_varint(bytes.fromhex('7bbd')) == (15293, 2) and decode_quic_varint(bytes.fromhex('25')) == (37, 1)",
            "for v in (0, 63, 64, 16383, 16384, (1<<30)-1, 1<<30, (1<<62)-1):\n    b = encode_quic_varint(v); assert decode_quic_varint(b) == (v, len(b))",
            "ok = False\ntry:\n    decode_quic_varint(b'\\x40')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `0 <= n < (1 << 62)` on encode and choose minimal width `1, 2, 4, 8`.\n"
            "2. Prefix-length self-framing invariant: inspect `prefix = buf[0] >> 6` to determine byte width `1 << prefix` in O(1), unpack big-endian integer, and mask off the top 2 prefix bits `val & ((1 << (8*w - 2)) - 1)` matching RFC 9000 Appendix A.1 test vectors!\n"
            "3. Guard truncated buffers with `ValueError`.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def encode_quic_varint(n: int) -> bytes:\n"
            '    """Encode 62-bit unsigned integer into RFC 9000 QUIC variable-length format."""\n'
            "    if n < 0 or n >= (1 << 62):\n"
            "        raise ValueError('QUIC varint out of range')\n"
            "    if n <= 63:\n"
            "        return bytes([n])\n"
            "    if n <= 16383:\n"
            "        return ((1 << 14) | n).to_bytes(2, 'big')\n"
            "    if n <= (1 << 30) - 1:\n"
            "        return ((2 << 30) | n).to_bytes(4, 'big')\n"
            "    return ((3 << 62) | n).to_bytes(8, 'big')\n\n\n"
            "def decode_quic_varint(buf: bytes) -> Tuple[int, int]:\n"
            '    """Decode RFC 9000 QUIC variable-length integer returning (value, bytes_consumed)."""\n'
            "    if not buf:\n"
            "        raise ValueError('empty QUIC varint')\n"
            "    prefix = buf[0] >> 6\n"
            "    w = 1 << prefix\n"
            "    if len(buf) < w:\n"
            "        raise ValueError('truncated QUIC varint')\n"
            "    raw = int.from_bytes(buf[:w], 'big')\n"
            "    mask = (1 << (8 * w - 2)) - 1\n"
            "    return raw & mask, w\n"
        ),
    ),
    _mk_n(
        "w3_net_bgp_best_path_select",
        "systems_design",
        "medium",
        "BGP Route Selection Decision Tie-Breaker & AS-Path Loop Rejector",
        "Given candidate BGP paths `[(local_pref, as_path, origin_type, med, router_id)]` (`origin_type` `'IGP' < 'EGP' < 'INCOMPLETE'`) and `local_asn: int`, drop any route containing `local_asn` in `as_path` (AS-path loop prevention!), then pick the single best route by RFC 4271 hierarchy: highest `local_pref` -> shortest `len(as_path)` -> lowest `origin` rank -> lowest `med` -> lowest `router_id`.",
        "select_best_bgp_route",
        "O(R * L) filter & single-pass min",
        ["network", "bgp", "routing", "loop-prevention"],
        [
            "r1 = (100, [65001, 65002], 'IGP', 50, '1.1.1.2')\nr2 = (100, [65001, 65003], 'IGP', 20, '1.1.1.3')\nr_loop = (200, [65000, 65001], 'IGP', 0, '1.1.1.1')\nassert select_best_bgp_route([r1, r2, r_loop], 65000) == r2",
            "assert select_best_bgp_route([(150, [1, 2, 3], 'IGP', 99, '9.9.9.9'), (100, [1], 'IGP', 0, '1.1.1.1')], 999)[0] == 150",
            "assert select_best_bgp_route([(100, [65000], 'IGP', 0, '1.1.1.1')], 65000) is None",
            "assert select_best_bgp_route([], 65000) is None",
            "a = (100, [1], 'EGP', 10, '1.1.1.1'); b = (100, [1], 'IGP', 99, '2.2.2.2')\nassert select_best_bgp_route([a, b], 2) == b",
        ],
        (
            "1. Filter out routes where `local_asn in as_path` immediately before comparing attributes.\n"
            "2. Lexicographic tuple preference invariant: map each loop-free route to `(-local_pref, len(as_path), origin_rank, med, router_id_tuple)` so standard `min` applies strict RFC 4271 tie-breaking consistently across all 5 attributes!\n"
            "3. Guard empty candidate lists returning `None`.\n"
            "4. Complexity: O(|routes| * avg_path) time and O(1) extra space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n"
            "BgpRoute = Tuple[int, List[int], str, int, str]\n\n\n"
            "def select_best_bgp_route(\n"
            "    routes: List[BgpRoute], local_asn: int\n"
            ") -> Optional[BgpRoute]:\n"
            '    """Select optimal loop-free BGP route via RFC 4271 decision hierarchy."""\n'
            "    ranks = {'IGP': 0, 'EGP': 1, 'INCOMPLETE': 2}\n"
            "    valid = [r for r in routes if local_asn not in r[1]]\n"
            "    if not valid:\n"
            "        return None\n"
            "    def key(r: BgpRoute) -> Tuple[int, int, int, int, Tuple[int, ...]]:\n"
            "        lp, path, orig, med, rid = r\n"
            "        ip_t = tuple(int(x) for x in rid.split('.'))\n"
            "        return (-lp, len(path), ranks.get(orig, 3), med, ip_t)\n"
            "    return min(valid, key=key)\n"
        ),
    ),
    _mk_n(
        "w3_net_dns_rr_wire_encode",
        "parsing_compilers",
        "medium",
        "RFC 1035 DNS Query Header + QNAME Wire Packet Builder & Header Parser",
        "Implement `build_dns_query(txid: int, qname: str, qtype: int = 1) -> bytes` packing 12-byte big-endian DNS header (`RD=1`, `QDCOUNT=1`) + length-prefixed DNS labels + root `\\x00` + `QTYPE` + `QCLASS=1` (`IN`), plus `parse_dns_header(pkt: bytes) -> dict[str, int]` unpacking `txid, qr, opcode, rcode, qdcount, ancount`.",
        "parse_dns_header",
        "O(L) DNS label serialization and O(1) header unpack",
        ["network", "dns", "rfc1035", "wire-format"],
        [
            "q = build_dns_query(0x1A2B, 'api.github.com.', qtype=28)\nh = parse_dns_header(q)\nassert h == {'txid': 0x1A2B, 'qr': 0, 'opcode': 0, 'rcode': 0, 'qdcount': 1, 'ancount': 0} and b'\\x03api\\x06github\\x03com\\x00' in q",
            "q = build_dns_query(1, 'example.com'); assert q[-4:] == b'\\x00\\x01\\x00\\x01'",
            "ok = False\ntry:\n    parse_dns_header(b'\\x00'*11)\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    build_dns_query(1, 'a.' + 'x'*64 + '.com')\nexcept ValueError:\n    ok = True\nassert ok",
            "q = build_dns_query(0, ''); assert q[12:] == b'\\x00\\x00\\x01\\x00\\x01'",
        ],
        (
            "1. Validate each non-empty label length `1 <= len(lbl) <= 63` per RFC 1035 §2.3.4.\n"
            "2. Big-endian bitfield framing invariant: pack 12-byte header `!HHHHHH` with flags `0x0100` (`RD=1`) and decode flags cleanly via bitmasks (`qr=(f>>15)&1`, `opcode=(f>>11)&0xF`, `rcode=f&0xF`) rejecting packets `< 12` bytes!\n"
            "3. Handle trailing dot `api.github.com.` and root empty `''` identically without emitting invalid 0-length inner labels.\n"
            "4. Complexity: O(|qname|) time and space."
        ),
        (
            "import struct\n"
            "from typing import Dict\n\n\n"
            "def build_dns_query(txid: int, qname: str, qtype: int = 1) -> bytes:\n"
            '    """Serialize RFC 1035 DNS standard query packet with RD=1."""\n'
            "    hdr = struct.pack('!HHHHHH', txid & 0xFFFF, 0x0100, 1, 0, 0, 0)\n"
            "    body = bytearray()\n"
            "    stripped = qname.strip('.')\n"
            "    if stripped:\n"
            "        for lbl in stripped.split('.'):\n"
            "            raw = lbl.encode('ascii')\n"
            "            if not (1 <= len(raw) <= 63):\n"
            "                raise ValueError('invalid DNS label length')\n"
            "            body.append(len(raw))\n"
            "            body.extend(raw)\n"
            "    body.append(0)\n"
            "    body.extend(struct.pack('!HH', qtype, 1))\n"
            "    return hdr + bytes(body)\n\n\n"
            "def parse_dns_header(pkt: bytes) -> Dict[str, int]:\n"
            '    """Unpack 12-byte RFC 1035 DNS header fields and flag bits."""\n'
            "    if len(pkt) < 12:\n"
            "        raise ValueError('truncated DNS header')\n"
            "    txid, flags, qd, an, _ns, _ar = struct.unpack('!HHHHHH', pkt[:12])\n"
            "    return {\n"
            "        'txid': txid,\n"
            "        'qr': (flags >> 15) & 1,\n"
            "        'opcode': (flags >> 11) & 0xF,\n"
            "        'rcode': flags & 0xF,\n"
            "        'qdcount': qd,\n"
            "        'ancount': an,\n"
            "    }\n"
        ),
    ),
    _mk_n(
        "w3_net_tls_alpn_extension_neg",
        "security_defensive",
        "easy",
        "TLS ALPN (RFC 7301) Wire Extension Encoder & Server Protocol Selector",
        "Encode client protocol preferences `protocols: list[str]` into RFC 7301 ALPN extension payload (`2-byte list_len + (1-byte len + proto)*`), and implement `negotiate_alpn(client_ext: bytes, server_prefs: list[str]) -> str | None` selecting the server's highest-priority offered match (fail closed on malformed length framing!).",
        "negotiate_alpn",
        "O(P) ALPN parse & set intersection",
        ["network", "tls", "alpn", "rfc7301"],
        [
            "ext = encode_alpn_list(['http/1.1', 'h2'])\nassert negotiate_alpn(ext, ['h2', 'http/1.1']) == 'h2' and negotiate_alpn(ext, ['h3']) is None",
            "assert negotiate_alpn(b'\\x00\\x05\\x02h2', ['h2']) is None",
            "assert negotiate_alpn(b'', ['h2']) is None",
            "ext = encode_alpn_list(['spdy/3']); assert negotiate_alpn(ext, []) is None",
            "ok = False\ntry:\n    encode_alpn_list([''])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Frame each non-empty protocol (`1..255` ASCII bytes) with a 1-byte length prefix under a 2-byte big-endian total byte count.\n"
            "2. Strict bounds & server-preference invariant: verify `list_len == len(client_ext) - 2` and exact exhaustion of inner items (rejecting truncated or padded extensions!), then return the FIRST item in `server_prefs` present in the decoded `client_set`!\n"
            "3. Guard empty lists safely.\n"
            "4. Complexity: O(|ext|) parse time."
        ),
        (
            "import struct\n"
            "from typing import List, Optional, Set\n\n\n"
            "def encode_alpn_list(protocols: List[str]) -> bytes:\n"
            '    """Encode protocol names into RFC 7301 TLS ALPN extension payload."""\n'
            "    body = bytearray()\n"
            "    for p in protocols:\n"
            "        b = p.encode('ascii')\n"
            "        if not (1 <= len(b) <= 255):\n"
            "            raise ValueError('bad ALPN protocol length')\n"
            "        body.append(len(b))\n"
            "        body.extend(b)\n"
            "    return struct.pack('!H', len(body)) + bytes(body)\n\n\n"
            "def negotiate_alpn(client_ext: bytes, server_prefs: List[str]) -> Optional[str]:\n"
            '    """Select server-preferred ALPN protocol from RFC 7301 client extension payload."""\n'
            "    if len(client_ext) < 2:\n"
            "        return None\n"
            "    tot = struct.unpack_from('!H', client_ext, 0)[0]\n"
            "    if tot != len(client_ext) - 2:\n"
            "        return None\n"
            "    pos = 2\n"
            "    offered: Set[str] = set()\n"
            "    while pos < len(client_ext):\n"
            "        ln = client_ext[pos]\n"
            "        pos += 1\n"
            "        if ln == 0 or pos + ln > len(client_ext):\n"
            "            return None\n"
            "        offered.add(client_ext[pos : pos + ln].decode('ascii'))\n"
            "        pos += ln\n"
            "    for pref in server_prefs:\n"
            "        if pref in offered:\n"
            "            return pref\n"
            "    return None\n"
        ),
    ),
    _mk_n(
        "w3_net_socks5_auth_parse",
        "parsing_compilers",
        "easy",
        "RFC 1928 SOCKS5 Target Request Frame Encoder & Address Extractor",
        "Implement `parse_socks5_request(pkt: bytes) -> tuple[int, str, int]` parsing RFC 1928 SOCKS5 connect/bind packet (`VER=5, CMD, RSV=0, ATYP` across `1=IPv4`, `3=DOMAIN`, `4=IPv6`, plus 2-byte big-endian port), validating exact length and returning `(cmd, host_str, port)` or raising `ValueError`.",
        "parse_socks5_request",
        "O(L) wire frame unpack",
        ["network", "socks5", "rfc1928", "proxy"],
        [
            "import ipaddress, struct\npkt = b'\\x05\\x01\\x00\\x01' + ipaddress.IPv4Address('93.184.216.34').packed + struct.pack('!H', 443)\nassert parse_socks5_request(pkt) == (1, '93.184.216.34', 443)",
            "import struct\npkt = b'\\x05\\x01\\x00\\x03\\x0bexample.com' + struct.pack('!H', 80)\nassert parse_socks5_request(pkt) == (1, 'example.com', 80)",
            "import ipaddress, struct\npkt = b'\\x05\\x01\\x00\\x04' + ipaddress.IPv6Address('2001:db8::1').packed + struct.pack('!H', 8443)\nassert parse_socks5_request(pkt) == (1, '2001:db8::1', 8443)",
            "ok = False\ntry:\n    parse_socks5_request(b'\\x04\\x01\\x00\\x01\\x7f\\x00\\x00\\x01\\x00\\x50')\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    parse_socks5_request(b'\\x05\\x01\\x01\\x01\\x7f\\x00\\x00\\x01\\x00\\x50')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate minimum 4-byte header `VER == 5`, `RSV == 0`, and dispatch `ATYP` in `{1, 3, 4}`.\n"
            "2. Exact-frame boundary invariant: verify `pos + addr_len + 2 == len(pkt)` (rejecting trailing smuggling bytes or truncated addresses) and decode IPv4/IPv6 addresses cleanly via `ipaddress`!\n"
            "3. Guard zero-length domains (`ATYP == 3, dlen == 0`) with `ValueError`.\n"
            "4. Complexity: O(|pkt|) time."
        ),
        (
            "import ipaddress\n"
            "import struct\n"
            "from typing import Tuple\n\n\n"
            "def parse_socks5_request(pkt: bytes) -> Tuple[int, str, int]:\n"
            '    """Decode RFC 1928 SOCKS5 target request across IPv4, domain, and IPv6 addresses."""\n'
            "    if len(pkt) < 7 or pkt[0] != 5 or pkt[2] != 0:\n"
            "        raise ValueError('invalid SOCKS5 header')\n"
            "    cmd, atyp = pkt[1], pkt[3]\n"
            "    pos = 4\n"
            "    if atyp == 1:\n"
            "        if pos + 4 + 2 != len(pkt):\n"
            "            raise ValueError('bad IPv4 SOCKS5 len')\n"
            "        host = str(ipaddress.IPv4Address(pkt[pos : pos + 4]))\n"
            "        pos += 4\n"
            "    elif atyp == 3:\n"
            "        dlen = pkt[pos]\n"
            "        pos += 1\n"
            "        if dlen == 0 or pos + dlen + 2 != len(pkt):\n"
            "            raise ValueError('bad domain SOCKS5 len')\n"
            "        host = pkt[pos : pos + dlen].decode('ascii')\n"
            "        pos += dlen\n"
            "    elif atyp == 4:\n"
            "        if pos + 16 + 2 != len(pkt):\n"
            "            raise ValueError('bad IPv6 SOCKS5 len')\n"
            "        host = str(ipaddress.IPv6Address(pkt[pos : pos + 16]))\n"
            "        pos += 16\n"
            "    else:\n"
            "        raise ValueError(f'unsupported ATYP {atyp}')\n"
            "    port = struct.unpack_from('!H', pkt, pos)[0]\n"
            "    return cmd, host, port\n"
        ),
    ),
    _mk_n(
        "w3_net_http_etag_precondition",
        "systems_design",
        "easy",
        "RFC 9110 HTTP `If-Match` / `If-None-Match` Weak/Strong ETag Precondition Evaluator",
        "Implement `check_http_preconditions(method: str, current_etag: str | None, if_match: str | None, if_none_match: str | None) -> int` returning HTTP status code `200` (proceed), `304` (Not Modified on `GET`/`HEAD` matching `If-None-Match`), or `412` (Precondition Failed on `If-Match` mismatch or unsafe write matching `If-None-Match`) following RFC 9110 §13.1 weak (`W/`) vs strong ETag comparison!",
        "check_http_preconditions",
        "O(T) ETag token scan and O(T) space",
        ["network", "http", "etag", "rfc9110"],
        [
            "assert check_http_preconditions('PUT', '\"v2\"', '\"v1\"', None) == 412",
            "assert check_http_preconditions('PUT', 'W/\"v1\"', '\"v1\"', None) == 412",
            "assert check_http_preconditions('GET', 'W/\"v1\"', None, '\"v1\"') == 304",
            "assert check_http_preconditions('PUT', '\"v1\"', None, '*') == 412",
            "assert check_http_preconditions('GET', '\"v2\"', None, '\"v1\"') == 200",
        ],
        (
            "1. Parse comma-separated ETag lists handling wildcard `'*'` cleanly.\n"
            "2. Strong vs Weak comparison invariant (RFC 9110 §8.8.3.2): `If-Match` MUST use STRONG comparison (both tags non-weak `not startswith('W/')` and byte-identical!), whereas `If-None-Match` uses WEAK comparison (stripping `'W/'` prefix, returning `304` on `GET`/`HEAD` or `412` on state-changing methods)!\n"
            "3. Handle `current_etag is None` cleanly (`'*'` fails `If-Match`).\n"
            "4. Complexity: O(|tags|) time."
        ),
        (
            "from typing import List, Optional\n\n\n"
            "def _split_etags(hdr: str) -> List[str]:\n"
            "    return [p.strip() for p in hdr.split(',') if p.strip()]\n\n\n"
            "def _strong_eq(a: str, b: str) -> bool:\n"
            "    return not a.startswith('W/') and not b.startswith('W/') and a == b\n\n\n"
            "def _weak_eq(a: str, b: str) -> bool:\n"
            "    sa = a[2:] if a.startswith('W/') else a\n"
            "    sb = b[2:] if b.startswith('W/') else b\n"
            "    return sa == sb\n\n\n"
            "def check_http_preconditions(\n"
            "    method: str,\n"
            "    current_etag: Optional[str],\n"
            "    if_match: Optional[str],\n"
            "    if_none_match: Optional[str],\n"
            ") -> int:\n"
            '    """Evaluate RFC 9110 HTTP If-Match / If-None-Match ETag preconditions."""\n'
            "    m = method.upper()\n"
            "    if if_match is not None:\n"
            "        tags = _split_etags(if_match)\n"
            "        if current_etag is None:\n"
            "            return 412\n"
            "        if '*' not in tags and not any(_strong_eq(current_etag, t) for t in tags):\n"
            "            return 412\n"
            "    if if_none_match is not None:\n"
            "        tags = _split_etags(if_none_match)\n"
            "        matched = current_etag is not None and (\n"
            "            '*' in tags or any(_weak_eq(current_etag, t) for t in tags)\n"
            "        )\n"
            "        if matched:\n"
            "            return 304 if m in ('GET', 'HEAD') else 412\n"
            "    return 200\n"
        ),
    ),
    _mk_n(
        "w3_net_http_range_byte_spec",
        "parsing_compilers",
        "medium",
        "RFC 9110 HTTP `Range: bytes=...` Byte-Range Parser & Content-Range Resolver",
        "Parse HTTP `Range` header `bytes=<spec1>,<spec2>` against total resource length `total_len: int` supporting explicit `[start, end]`, open-ended `[start, total-1]`, and suffix `[-suffix_len]` ranges, returning `(status, resolved_inclusive_ranges)` (`206` with clamped pairs, `200` if syntax unrecognized, or `416` if unsatisfiable!).",
        "parse_http_byte_range",
        "O(R) range validation and O(R) space",
        ["network", "http", "byte-range", "rfc9110"],
        [
            "assert parse_http_byte_range('bytes=0-9, 20-', 30) == (206, [(0, 9), (20, 29)])",
            "assert parse_http_byte_range('bytes=-5', 100) == (206, [(95, 99)])",
            "assert parse_http_byte_range('bytes=50-60', 20) == (416, [])",
            "assert parse_http_byte_range('bytes=10-5', 20) == (200, [])",
            "assert parse_http_byte_range('items=0-5', 20) == (200, [])",
        ],
        (
            "1. Ignore non-`bytes=` units returning `(200, [])` and reject inverted/non-numeric specs as `200` per RFC 9110 §14.1.2.\n"
            "2. Range clamping & satisfiability invariant: resolve `start-end` clamped to `end = min(end, total_len - 1)` when `start < total_len`, resolve suffix `-k` to `[max(0, total_len - k), total_len - 1]` when `k > 0 and total_len > 0`, and return `(416, [])` if ZERO ranges are satisfiable!\n"
            "3. Handle `total_len == 0` returning `416` cleanly.\n"
            "4. Complexity: O(|ranges|) time."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def parse_http_byte_range(\n"
            "    header: str, total_len: int\n"
            ") -> Tuple[int, List[Tuple[int, int]]]:\n"
            '    """Parse HTTP Range: bytes=... header resolving inclusive ranges against total_len."""\n'
            "    h = header.strip()\n"
            "    if not h.lower().startswith('bytes='):\n"
            "        return 200, []\n"
            "    specs = [s.strip() for s in h[6:].split(',') if s.strip()]\n"
            "    if not specs:\n"
            "        return 200, []\n"
            "    parsed: List[Tuple[int, int]] = []\n"
            "    unsatisfiable = False\n"
            "    for sp in specs:\n"
            "        if '-' not in sp:\n"
            "            return 200, []\n"
            "        a, b = sp.split('-', 1)\n"
            "        if a == '' and b.isdigit():\n"
            "            suf = int(b)\n"
            "            if suf == 0 or total_len <= 0:\n"
            "                unsatisfiable = True\n"
            "            else:\n"
            "                parsed.append((max(0, total_len - suf), total_len - 1))\n"
            "        elif a.isdigit() and (b == '' or b.isdigit()):\n"
            "            lo = int(a)\n"
            "            hi = (total_len - 1) if b == '' else int(b)\n"
            "            if b != '' and hi < lo:\n"
            "                return 200, []\n"
            "            if lo >= total_len:\n"
            "                unsatisfiable = True\n"
            "            else:\n"
            "                parsed.append((lo, min(hi, total_len - 1)))\n"
            "        else:\n"
            "            return 200, []\n"
            "    if not parsed and unsatisfiable:\n"
            "        return 416, []\n"
            "    return (206, parsed) if parsed else (200, [])\n"
        ),
    ),
    _mk_n(
        "w3_net_acl_firewall_five_tuple",
        "security_defensive",
        "medium",
        "Ordered Stateless 5-Tuple IPv4/CIDR ACL Firewall Evaluator (`ALLOW` / `DENY`)",
        "Evaluate ordered firewall rules `[(action, proto, src_cidr, dst_cidr, port_lo, port_hi)]` against incoming packets `(proto, src_ip, dst_ip, dst_port)` (default-deny `'DENY'` if no rule matches, supporting `'ANY'` proto and `'0.0.0.0/0'`), returning `(matched_rule_index_or_neg1, action)`.",
        "eval_firewall_acl",
        "O(R) ordered rule evaluation",
        ["network", "firewall", "acl", "cidr"],
        [
            "rules = [('DENY', 'TCP', '10.0.0.5/32', '0.0.0.0/0', 22, 22), ('ALLOW', 'TCP', '10.0.0.0/8', '192.168.1.0/24', 443, 443)]\nassert eval_firewall_acl(rules, 'TCP', '10.0.0.5', '192.168.1.10', 22) == (0, 'DENY') and eval_firewall_acl(rules, 'TCP', '10.0.0.6', '192.168.1.10', 443) == (1, 'ALLOW')",
            "assert eval_firewall_acl([], 'TCP', '1.1.1.1', '2.2.2.2', 80) == (-1, 'DENY')",
            "rules = [('ALLOW', 'ANY', '0.0.0.0/0', '0.0.0.0/0', 1, 65535)]\nassert eval_firewall_acl(rules, 'UDP', '8.8.8.8', '1.1.1.1', 53) == (0, 'ALLOW')",
            "rules = [('ALLOW', 'TCP', '10.0.0.0/8', '0.0.0.0/0', 80, 80)]\nassert eval_firewall_acl(rules, 'UDP', '10.0.0.1', '1.1.1.1', 80) == (-1, 'DENY')",
            "rules = [('ALLOW', 'TCP', '10.0.0.0/8', '0.0.0.0/0', 8000, 8080)]\nassert eval_firewall_acl(rules, 'TCP', '10.1.2.3', '8.8.8.8', 8080) == (0, 'ALLOW')",
        ],
        (
            "1. Pre-parse CIDR prefixes and IPv4 addresses to integers.\n"
            "2. First-match & default-deny invariant: evaluate rules strictly top-to-bottom returning `(idx, action)` on the first rule matching protocol, `src in src_net`, `dst in dst_net`, and `port_lo <= port <= port_hi`, falling through cleanly to `(-1, 'DENY')`!\n"
            "3. Handle `'ANY'` wildcard protocol cleanly.\n"
            "4. Complexity: O(|rules|) per packet."
        ),
        (
            "import ipaddress\n"
            "from typing import List, Tuple\n\n"
            "AclRule = Tuple[str, str, str, str, int, int]\n\n\n"
            "def eval_firewall_acl(\n"
            "    rules: List[AclRule], proto: str, src_ip: str, dst_ip: str, dst_port: int\n"
            ") -> Tuple[int, str]:\n"
            '    """Evaluate ordered stateless firewall ACL rules with default-deny fallback."""\n'
            "    sip = ipaddress.IPv4Address(src_ip)\n"
            "    dip = ipaddress.IPv4Address(dst_ip)\n"
            "    pu = proto.upper()\n"
            "    for idx, (act, rproto, scidr, dcidr, plo, phi) in enumerate(rules):\n"
            "        if rproto.upper() != 'ANY' and rproto.upper() != pu:\n"
            "            continue\n"
            "        if sip in ipaddress.IPv4Network(scidr, strict=False) and dip in ipaddress.IPv4Network(dcidr, strict=False):\n"
            "            if plo <= dst_port <= phi:\n"
            "                return idx, act\n"
            "    return -1, 'DENY'\n"
        ),
    ),
    _mk_n(
        "w3_net_dhcp_lease_pool",
        "systems_design",
        "medium",
        "Deterministic DHCP IPv4 Address Pool Allocator with Expiry Reclaim & MAC Affinity",
        "Implement `DHCPPool(ips: list[str], ttl_sec: int)` with `discover_lease(mac: str, now_ts: int) -> str | None` returning an already-active lease for `mac` (renewing expiry), reclaiming the earliest-available expired lease (preferring `mac`'s previously held IP if still free!), or picking the smallest unused IP; plus `release(mac)`.",
        "DHCPPool",
        "O(N) lease scan and O(N) address table",
        ["network", "dhcp", "ipam", "lease-management"],
        [
            "p = DHCPPool(['10.0.0.1', '10.0.0.2'], 60); assert p.discover_lease('aa:1', 0) == '10.0.0.1' and p.discover_lease('aa:1', 30) == '10.0.0.1' and p.discover_lease('aa:2', 30) == '10.0.0.2' and p.discover_lease('aa:3', 40) is None",
            "p = DHCPPool(['10.0.0.1'], 10); assert p.discover_lease('m1', 0) == '10.0.0.1' and p.discover_lease('m2', 10) == '10.0.0.1'",
            "p = DHCPPool(['10.0.0.1', '10.0.0.2'], 10); p.discover_lease('m1', 0); p.release('m1'); assert p.discover_lease('m2', 5) == '10.0.0.1'",
            "p = DHCPPool(['10.0.0.1', '10.0.0.2'], 10); p.discover_lease('m1', 0); p.discover_lease('m2', 20); assert p.discover_lease('m1', 25) == '10.0.0.2'",
            "p = DHCPPool([], 10); assert p.discover_lease('m1', 0) is None",
        ],
        (
            "1. Track `leases: dict[ip, tuple[mac, expiry]]` and `last_ip: dict[mac, ip]`.\n"
            "2. MAC-affinity & expiry reclaim invariant: purge expired leases (`expiry <= now_ts`) lazily at the start of `discover_lease`, check active renewal for `mac` first, try `mac`'s sticky `last_ip` if free, else allocate lowest ordered free pool IP!\n"
            "3. Guard empty pool exhaustion returning `None`.\n"
            "4. Complexity: O(|pool|) per lease operation."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "class DHCPPool:\n"
            '    """DHCP IPv4 lease pool with MAC stickiness, TTL renewal, and expiry reclamation."""\n\n'
            "    def __init__(self, ips: List[str], ttl_sec: int) -> None:\n"
            "        self.ips = list(ips)\n"
            "        self.ttl = ttl_sec\n"
            "        self.active: Dict[str, Tuple[str, int]] = {}\n"
            "        self.mac_to_ip: Dict[str, str] = {}\n\n"
            "    def _gc(self, now_ts: int) -> None:\n"
            "        expired = [ip for ip, (_, exp) in self.active.items() if exp <= now_ts]\n"
            "        for ip in expired:\n"
            "            del self.active[ip]\n\n"
            "    def discover_lease(self, mac: str, now_ts: int) -> Optional[str]:\n"
            "        self._gc(now_ts)\n"
            "        for ip, (owner, _) in self.active.items():\n"
            "            if owner == mac:\n"
            "                self.active[ip] = (mac, now_ts + self.ttl)\n"
            "                return ip\n"
            "        sticky = self.mac_to_ip.get(mac)\n"
            "        if sticky is not None and sticky not in self.active:\n"
            "            self.active[sticky] = (mac, now_ts + self.ttl)\n"
            "            return sticky\n"
            "        for ip in self.ips:\n"
            "            if ip not in self.active:\n"
            "                self.active[ip] = (mac, now_ts + self.ttl)\n"
            "                self.mac_to_ip[mac] = ip\n"
            "                return ip\n"
            "        return None\n\n"
            "    def release(self, mac: str) -> None:\n"
            "        for ip in [k for k, (owner, _) in self.active.items() if owner == mac]:\n"
            "            del self.active[ip]\n"
        ),
    ),
    _mk_n(
        "w3_net_tls_record_reassemble",
        "parsing_compilers",
        "easy",
        "TLS 1.3 Record Layer Header Framer (`type | legacy_version | length`)",
        "Split a concatenated TLS TCP stream `buf: bytes` into individual records `[(content_type, legacy_ver, fragment)]` reading 5-byte headers (`!BHH`, enforcing `length <= 16640` RFC 8446 record cap) and returning `(records, remaining_partial_bytes)`.",
        "split_tls_records",
        "O(B) zero-copy framing and O(R) list space",
        ["network", "tls", "record-layer", "rfc8446"],
        [
            "import struct\nr1 = struct.pack('!BHH', 22, 0x0303, 3) + b'abc'\nr2 = struct.pack('!BHH', 23, 0x0303, 2) + b'xy'\nrecs, rem = split_tls_records(r1 + r2 + b'\\x17\\x03')\nassert recs == [(22, 0x0303, b'abc'), (23, 0x0303, b'xy')] and rem == b'\\x17\\x03'",
            "assert split_tls_records(b'') == ([], b'')",
            "import struct\nr = struct.pack('!BHH', 22, 0x0303, 10) + b'short'\nassert split_tls_records(r) == ([], r)",
            "import struct\nbad = struct.pack('!BHH', 23, 0x0303, 17000)\nok = False\ntry:\n    split_tls_records(bad)\nexcept ValueError:\n    ok = True\nassert ok",
            "import struct\nr = struct.pack('!BHH', 20, 0x0303, 1) + b'\\x01'\nassert split_tls_records(r) == ([(20, 0x0303, b'\\x01')], b'')",
        ],
        (
            "1. Loop while `len(buf) - pos >= 5` reading `(ctype, ver, length) = struct.unpack_from('!BHH', buf, pos)`.\n"
            "2. RFC 8446 record-bound invariant: reject oversized fragments `length > 16640` (`2^14 + 256` max AEAD ciphertext expansion!) immediately with `ValueError`, while cleanly pausing on incomplete TCP payloads returning leftover `buf[pos:]` for the next `recv()`!\n"
            "3. Emit exact `(ctype, ver, fragment)` tuples.\n"
            "4. Complexity: O(|buf|) time."
        ),
        (
            "import struct\n"
            "from typing import List, Tuple\n\n\n"
            "def split_tls_records(buf: bytes) -> Tuple[List[Tuple[int, int, bytes]], bytes]:\n"
            '    """Split TLS TCP buffer into validated (type, version, fragment) records + trailing tail."""\n'
            "    recs: List[Tuple[int, int, bytes]] = []\n"
            "    pos = 0\n"
            "    n = len(buf)\n"
            "    while pos + 5 <= n:\n"
            "        ctype, ver, length = struct.unpack_from('!BHH', buf, pos)\n"
            "        if length > 16640:\n"
            "            raise ValueError('TLS record_overflow (> 16640 bytes)')\n"
            "        if pos + 5 + length > n:\n"
            "            break\n"
            "        recs.append((ctype, ver, buf[pos + 5 : pos + 5 + length]))\n"
            "        pos += 5 + length\n"
            "    return recs, buf[pos:]\n"
        ),
    ),
]
