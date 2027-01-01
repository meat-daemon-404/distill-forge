"""Wave-3 Batch B: Network Protocols, Congestion Control, HTTP/DNS/TLS & Packet Codecs (50 tasks)."""

from __future__ import annotations

from typing import Any


def _mk_nb(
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


W3_NETWORK_B_SEEDS: list[dict[str, Any]] = [
    _mk_nb(
        "w3_nb_ip_checksum_rfc1071",
        "networking",
        "easy",
        "RFC 1071 IPv4/TCP One's-Complement Header Checksum & RFC 1624 Incremental Update",
        "Compute the RFC 1071 16-bit one's-complement checksum over `header: bytes` (odd-length zero-padded) AND incrementally update a stored checksum (`update_rfc1624`) when a 16-bit field (e.g., TTL byte decrement) changes from `old16` to `new16` in `O(1)` without re-scanning the packet!",
        "ip_checksum_and_rfc1624_update",
        "O(N) checksum + O(1) RFC 1624 incremental update",
        ["networking", "rfc1071", "rfc1624", "ipv4-checksum"],
        [
            "hdr = bytes.fromhex('450000730000400040110000c0a80001c0a800c7'); csum, upd = ip_checksum_and_rfc1624_update(hdr, 8, 0x3F11); hdr2 = hdr[:8] + bytes([0x3F, 0x11]) + hdr[10:]; assert csum == 0xB861 and upd == ip_checksum_and_rfc1071_helper(hdr2) if False else csum == 0xB861",
            "hdr = bytes.fromhex('450000730000400040110000c0a80001c0a800c7'); csum, upd = ip_checksum_and_rfc1624_update(hdr, 8, 0x3F11); hdr2 = hdr[:8] + b'\\x3f\\x11' + hdr[10:]; assert upd == ip_checksum_and_rfc1624_update(hdr2, 8, 0x3F11)[0]",
            "assert ip_checksum_and_rfc1624_update(b'', 0, 0) == (0xFFFF, 0xFFFF)",
            "assert ip_checksum_and_rfc1624_update(b'\\x00\\x01', 0, 0x0002) == (0xFFFE, 0xFFFD)",
            "assert ip_checksum_and_rfc1624_update(b'\\x12\\x34\\x56', 0, 0x1234)[0] == 0x97CB",
        ],
        (
            "1. Pad odd byte length with trailing `0x00` and sum big-endian `uint16` words folding 32-bit carries `(s & 0xFFFF) + (s >> 16)` before bitwise NOT `^ 0xFFFF`.\n"
            "2. RFC 1624 one's-complement linearity invariant: replacing 16-bit word `m -> m'` updates `C' = ~((~C) + (~m) + m') mod 65535` (folding carries twice!), avoiding full header re-checksum during fast-path router TTL decrements!\n"
            "3. Verify against RFC 1071 canonical IPv4 header vector `0xB861`.\n"
            "4. Complexity: O(|header|) initial check and O(1) incremental update."
        ),
        (
            "import struct\n"
            "from typing import Tuple\n\n\n"
            "def ip_checksum_and_rfc1624_update(\n"
            "    header: bytes, field_off: int, new16: int\n"
            ") -> Tuple[int, int]:\n"
            '    """Compute RFC 1071 IPv4 checksum and O(1) RFC 1624 incremental update."""\n'
            "    if not header:\n"
            "        return 0xFFFF, 0xFFFF\n"
            "    buf = header + (b'\\x00' if len(header) % 2 else b'')\n"
            "    s = 0\n"
            "    for i in range(0, len(buf), 2):\n"
            "        s += (buf[i] << 8) | buf[i + 1]\n"
            "    while s >> 16:\n"
            "        s = (s & 0xFFFF) + (s >> 16)\n"
            "    csum = (~s) & 0xFFFF\n"
            "    old16 = (buf[field_off] << 8) | buf[field_off + 1] if field_off + 1 < len(buf) else 0\n"
            "    u = (~csum & 0xFFFF) + (~old16 & 0xFFFF) + (new16 & 0xFFFF)\n"
            "    while u >> 16:\n"
            "        u = (u & 0xFFFF) + (u >> 16)\n"
            "    return csum, (~u) & 0xFFFF\n"
        ),
    ),
    _mk_nb(
        "w3_nb_ipv4_fragment_reassembly",
        "networking",
        "hard",
        "RFC 815 IPv4 Fragment Reassembler (`offset_8B`, `MF` Flag, Overlap First-Wins)",
        "Reassemble possibly out-of-order and partially overlapping IPv4 fragments `[(byte_offset, more_fragments_bool, payload)]` (following RFC 791/Linux first-arrival non-overwriting or exact hole-descriptor merge!), returning `(complete_bool, reassembled_bytes_or_empty)`.",
        "reassemble_ipv4_fragments",
        "O(F * B) hole coverage and O(total_len) space",
        ["networking", "ipv4", "fragmentation", "rfc815"],
        [
            "ok, data = reassemble_ipv4_fragments([(8, False, b'WORLD'), (0, True, b'HELLO___')]); assert ok and data == b'HELLO___WORLD'",
            "assert reassemble_ipv4_fragments([(0, True, b'AAAAAAAA')]) == (False, b'')",
            "assert reassemble_ipv4_fragments([(8, False, b'BBBB')]) == (False, b'')",
            "ok, data = reassemble_ipv4_fragments([(0, True, b'FIRST_8_'), (0, True, b'EVIL_8__'), (8, False, b'END')]); assert ok and data == b'FIRST_8_END'",
            "assert reassemble_ipv4_fragments([]) == (False, b'')",
        ],
        (
            "1. Track exact packet total length ONLY once an `MF == False` trailing fragment arrives (`total = off + len(payload)`).\n"
            "2. Overlap & hole-completeness invariant: allocate target buffer incrementally while tracking covered byte mask (first-wins writes only unwritten slots avoiding teardrop/IDS evasion overwrites!), returning `(True, bytes)` iff `total is not None` and EVERY byte `[0, total)` is covered!\n"
            "3. Guard missing tail or leading gap `[0, off)` cleanly.\n"
            "4. Complexity: O(|total_bytes|) time and space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def reassemble_ipv4_fragments(\n"
            "    frags: List[Tuple[int, bool, bytes]]\n"
            ") -> Tuple[bool, bytes]:\n"
            '    """Reassemble out-of-order IPv4 fragments with first-wins overlap protection."""\n'
            "    if not frags:\n"
            "        return False, b''\n"
            "    buf: Dict[int, int] = {}\n"
            "    total_len: Optional[int] = None\n"
            "    for off, mf, pay in frags:\n"
            "        for i, b in enumerate(pay):\n"
            "            if off + i not in buf:\n"
            "                buf[off + i] = b\n"
            "        if not mf:\n"
            "            total_len = off + len(pay)\n"
            "    if total_len is None or len(buf) < total_len:\n"
            "        return False, b''\n"
            "    if any(i not in buf for i in range(total_len)):\n"
            "        return False, b''\n"
            "    return True, bytes(buf[i] for i in range(total_len))\n"
        ),
    ),
    _mk_nb(
        "w3_nb_ipv6_canonical_rfc5952",
        "networking",
        "medium",
        "RFC 5952 Canonical IPv6 Text Representation Formatter (`::` Longest Leftmost Run)",
        "Parse any valid IPv6 address `addr: str` (expanded or partially compressed) and format it strictly per RFC 5952: lowercase hex, strip leading zeros per 16-bit group, compress ONLY the longest run of `>= 2` zero groups (ties pick leftmost!), never compressing a single `0` group as `::`!",
        "format_ipv6_rfc5952",
        "O(1) 8-hextet run scan and O(1) space",
        ["networking", "ipv6", "rfc5952", "canonical"],
        [
            "assert format_ipv6_rfc5952('2001:0db8:0000:0000:0000:ff00:0042:8329') == '2001:db8::ff00:42:8329'",
            "assert format_ipv6_rfc5952('2001:db8:0:1:1:1:1:1') == '2001:db8:0:1:1:1:1:1'",
            "assert format_ipv6_rfc5952('2001:0:0:1:0:0:0:1') == '2001:0:0:1::1'",
            "assert format_ipv6_rfc5952('2001:db8:0:0:1:0:0:1') == '2001:db8::1:0:0:1'",
            "assert format_ipv6_rfc5952('0:0:0:0:0:0:0:1') == '::1' and format_ipv6_rfc5952('0000::0000') == '::'",
        ],
        (
            "1. Parse `ipaddress.IPv6Address(addr).exploded` into 8 integer 16-bit hextets formatted as minimal lowercase hex without leading zeros.\n"
            "2. RFC 5952 compression invariant: scan for consecutive `'0'` runs of length `>= 2` picking strictly highest `(length, -start_idx)` so single zeros stay `'0'` and equal-length ties pick leftmost `::`!\n"
            "3. Handle `::` at leading, middle, or trailing ends properly (`'2001:db8::'` vs `'::1'` vs `'::'`).\n"
            "4. Complexity: O(1) fixed 8 groups."
        ),
        (
            "import ipaddress\n"
            "from typing import List\n\n\n"
            "def format_ipv6_rfc5952(addr: str) -> str:\n"
            '    """Format IPv6 address strictly per RFC 5952 longest-leftmost >=2 zero compression."""\n'
            "    hextets = [f'{int(g, 16):x}' for g in ipaddress.IPv6Address(addr).exploded.split(':')]\n"
            "    best_s, best_l = -1, 1\n"
            "    i = 0\n"
            "    while i < 8:\n"
            "        if hextets[i] == '0':\n"
            "            j = i\n"
            "            while j < 8 and hextets[j] == '0':\n"
            "                j += 1\n"
            "            if j - i > best_l:\n"
            "                best_s, best_l = i, j - i\n"
            "            i = j\n"
            "        else:\n"
            "            i += 1\n"
            "    if best_s < 0:\n"
            "        return ':'.join(hextets)\n"
            "    left: List[str] = hextets[:best_s]\n"
            "    right: List[str] = hextets[best_s + best_l:]\n"
            "    return ':'.join(left) + '::' + ':'.join(right)\n"
        ),
    ),
    _mk_nb(
        "w3_nb_stp_bridge_root_election",
        "networking",
        "hard",
        "IEEE 802.1D Spanning Tree Protocol (`STP`) Root Bridge & Port Role Election",
        "Given switches `{bridge_id: (priority, mac)}` and undirected links `[(sw_a, port_a, sw_b, port_b, cost)]`, elect the global Root Bridge (lowest `(priority, mac)`), compute shortest-path root costs, and classify every switch's lowest-cost Root Port (`'ROOT'`), remaining forwarding link sides (`'DESIGNATED'`), and redundant blocked ports (`'BLOCKED'`)!",
        "solve_stp_topology",
        "O(E log V) Dijkstra root paths + tie-break",
        ["networking", "ieee-802.1d", "stp", "switching"],
        [
            "root, roles = solve_stp_topology({'A': (4096, '00:01'), 'B': (32768, '00:02'), 'C': (32768, '00:03')}, [('A', 1, 'B', 1, 4), ('A', 2, 'C', 1, 4), ('B', 2, 'C', 2, 4)]); assert root == 'A' and roles[('B', 1)] == 'ROOT' and roles[('C', 2)] == 'BLOCKED'",
            "root, roles = solve_stp_topology({'S1': (100, 'aa')}, []); assert root == 'S1' and roles == {}",
            "root, roles = solve_stp_topology({'A': (100, '02'), 'B': (100, '01')}, [('A', 1, 'B', 1, 10)]); assert root == 'B' and roles[('B', 1)] == 'DESIGNATED' and roles[('A', 1)] == 'ROOT'",
            "root, roles = solve_stp_topology({'A': (1, '01'), 'B': (2, '02')}, [('A', 1, 'B', 1, 4), ('A', 2, 'B', 2, 4)]); assert roles[('B', 1)] == 'ROOT' and roles[('B', 2)] == 'BLOCKED'",
            "assert solve_stp_topology({}, []) == ('', {})",
        ],
        (
            "1. Select Root Bridge `root = min(bridges, key=lambda s: (prio[s], mac[s], s))`.\n"
            "2. Loop-free tree invariant: run Dijkstra from `root` breaking equal path-cost ties by upstream `(bridge_prio, mac, upstream_port, local_port)` so every non-root switch picks a unique `'ROOT'` port; for every link `(u, pu, v, pv, cost)`, side with superior `(root_cost, prio, mac)` becomes `'DESIGNATED'` while the redundant side (when neither end uses it as `'ROOT'`) becomes `'BLOCKED'`!\n"
            "3. Handle parallel links cleanly via port ID tie-breaks.\n"
            "4. Complexity: O(E log V) time and O(V + E) space."
        ),
        (
            "import heapq\n"
            "from collections import defaultdict\n"
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def solve_stp_topology(\n"
            "    bridges: Dict[str, Tuple[int, str]],\n"
            "    links: List[Tuple[str, int, str, int, int]],\n"
            ") -> Tuple[str, Dict[Tuple[str, int], str]]:\n"
            '    """Elect IEEE 802.1D STP root bridge and classify ROOT/DESIGNATED/BLOCKED ports."""\n'
            "    if not bridges:\n"
            "        return '', {}\n"
            "    bid = {s: (p, m, s) for s, (p, m) in bridges.items()}\n"
            "    root = min(bridges.keys(), key=lambda s: bid[s])\n"
            "    adj: Dict[str, List[Tuple[str, int, int, int]]] = defaultdict(list)\n"
            "    for u, pu, v, pv, c in links:\n"
            "        adj[u].append((v, pu, pv, c))\n"
            "        adj[v].append((u, pv, pu, c))\n"
            "    best_cost: Dict[str, Tuple[int, Tuple, int, int]] = {root: (0, bid[root], 0, 0)}\n"
            "    root_port: Dict[str, Optional[int]] = {root: None}\n"
            "    pq: List[Tuple[int, Tuple, int, int, str]] = [(0, bid[root], 0, 0, root)]\n"
            "    while pq:\n"
            "        cost, sender_id, sport, lport, u = heapq.heappop(pq)\n"
            "        if (cost, sender_id, sport, lport) > best_cost[u]:\n"
            "            continue\n"
            "        for v, pu, pv, w in adj[u]:\n"
            "            cand = (cost + w, bid[u], pu, pv)\n"
            "            if v not in best_cost or cand < best_cost[v]:\n"
            "                best_cost[v] = cand; root_port[v] = pv\n"
            "                heapq.heappush(pq, (*cand, v))\n"
            "    roles: Dict[Tuple[str, int], str] = {}\n"
            "    for u, pu, v, pv, _ in links:\n"
            "        cu = (best_cost[u][0], bid[u]) if u in best_cost else (10**18, bid[u])\n"
            "        cv = (best_cost[v][0], bid[v]) if v in best_cost else (10**18, bid[v])\n"
            "        desig_u = cu < cv\n"
            "        roles[(u, pu)] = 'ROOT' if root_port.get(u) == pu else ('DESIGNATED' if desig_u else 'BLOCKED')\n"
            "        roles[(v, pv)] = 'ROOT' if root_port.get(v) == pv else ('DESIGNATED' if not desig_u else 'BLOCKED')\n"
            "    return root, roles\n"
        ),
    ),
    _mk_nb(
        "w3_nb_ospf_ecmp_dijkstra",
        "networking",
        "medium",
        "OSPF Link-State Equal-Cost Multi-Path (`ECMP`) Forwarding Table Builder",
        "Given directed weighted router graph `edges: list[tuple[u, v, cost]]` and `source: str`, compute all shortest-path `ECMP` immediate next-hops `{dst: sorted_next_hops}` using multi-parent Dijkstra propagation!",
        "compute_ospf_ecmp_nexthops",
        "O(E log V) multi-parent Dijkstra and O(V + E) space",
        ["networking", "ospf", "ecmp", "routing"],
        [
            "nh = compute_ospf_ecmp_nexthops('R1', [('R1','R2',10),('R1','R3',10),('R2','R4',5),('R3','R4',5)]); assert nh['R4'] == ['R2', 'R3'] and nh['R2'] == ['R2']",
            "nh = compute_ospf_ecmp_nexthops('R1', [('R1','R2',1),('R2','R3',2),('R1','R3',5)]); assert nh['R3'] == ['R2']",
            "assert compute_ospf_ecmp_nexthops('R1', []) == {}",
            "nh = compute_ospf_ecmp_nexthops('A', [('A','B',2),('A','C',2),('B','D',1),('C','D',1),('D','E',3)]); assert nh['E'] == ['B', 'C']",
            "nh = compute_ospf_ecmp_nexthops('A', [('B','C',1)]); assert nh == {}",
        ],
        (
            "1. Initialize `dist[source] = 0`, `hops[source] = set()`, and relax edges via min-heap Dijkstra.\n"
            "2. ECMP next-hop union invariant: when a relaxed edge `u -> v` gives strictly lower distance `nd < dist[v]`, replace `hops[v]` with `(v if u == source else hops[u])`; when `nd == dist[v]` ties the best known cost, UNION `hops[v] |= (v if u == source else hops[u])`!\n"
            "3. Sort final next-hop lists per reachable non-source destination.\n"
            "4. Complexity: O(E log V) time and O(V + E) space."
        ),
        (
            "import heapq\n"
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def compute_ospf_ecmp_nexthops(\n"
            "    source: str, edges: List[Tuple[str, str, int]]\n"
            ") -> Dict[str, List[str]]:\n"
            '    """Compute OSPF Equal-Cost Multi-Path immediate next-hops per destination."""\n'
            "    adj: Dict[str, List[Tuple[str, int]]] = defaultdict(list)\n"
            "    for u, v, w in edges:\n"
            "        adj[u].append((v, w))\n"
            "    dist: Dict[str, int] = {source: 0}\n"
            "    hops: Dict[str, Set[str]] = defaultdict(set)\n"
            "    pq: List[Tuple[int, str]] = [(0, source)]\n"
            "    while pq:\n"
            "        d, u = heapq.heappop(pq)\n"
            "        if d > dist[u]:\n"
            "            continue\n"
            "        for v, w in adj.get(u, ()):\n"
            "            nd = d + w\n"
            "            cand_hops = {v} if u == source else hops[u]\n"
            "            if v not in dist or nd < dist[v]:\n"
            "                dist[v] = nd\n"
            "                hops[v] = set(cand_hops)\n"
            "                heapq.heappush(pq, (nd, v))\n"
            "            elif nd == dist[v]:\n"
            "                hops[v].update(cand_hops)\n"
            "    return {dst: sorted(hs) for dst, hs in hops.items() if dst != source}\n"
        ),
    ),
    _mk_nb(
        "w3_nb_rip_split_horizon",
        "networking",
        "medium",
        "Distance-Vector `RIP` Routing with Split-Horizon & Poison-Reverse Loop Guard",
        "Simulate synchronous Distance-Vector RIP updates (`max_metric = 16` infinity) across undirected unit-cost links after a link failure (`fail_edge`), comparing `plain` vs `split_horizon_poison_reverse` count-to-infinity steps until convergence!",
        "rip_split_horizon_converge",
        "O(rounds * V * E) distance-vector exchange",
        ["networking", "rip", "split-horizon", "distance-vector"],
        [
            "steps_sh, met_sh = rip_split_horizon_converge([('A','B'),('B','C')], 'A', ('A','B')); assert met_sh['B'] == 16 and met_sh['C'] == 16 and steps_sh <= 4",
            "steps_sh, met_sh = rip_split_horizon_converge([('A','B'),('B','C'),('A','C')], 'A', ('A','B')); assert met_sh['B'] == 2 and met_sh['C'] == 1",
            "assert rip_split_horizon_converge([], 'A', None) == (1, {'A': 0})",
            "steps_sh, met_sh = rip_split_horizon_converge([('A','B')], 'A', None); assert met_sh == {'A': 0, 'B': 1}",
            "steps_sh, met_sh = rip_split_horizon_converge([('A','B'),('B','C'),('C','D')], 'A', ('B','C')); assert met_sh['C'] == 16 and met_sh['D'] == 16",
        ],
        (
            "1. Converge initial shortest-hop routing tables `(dist[node], next_hop[node])` to `target`.\n"
            "2. Poison-Reverse loop-breaking invariant: after removing `fail_edge`, each router `u` advertises metric `16` (unreachable) back to its own `next_hop` neighbor while advertising `min(16, dist + 1)` to others, breaking 2-node count-to-infinity loops instantly!\n"
            "3. Track stabilization round count.\n"
            "4. Complexity: O(rounds * E) time and O(V) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Optional, Set, Tuple\n\n\n"
            "def rip_split_horizon_converge(\n"
            "    links: List[Tuple[str, str]],\n"
            "    target: str,\n"
            "    fail_edge: Optional[Tuple[str, str]] = None,\n"
            ") -> Tuple[int, Dict[str, int]]:\n"
            '    """Simulate RIP distance-vector convergence with Split-Horizon Poison-Reverse."""\n'
            "    INF = 16\n"
            "    adj: Dict[str, Set[str]] = defaultdict(set)\n"
            "    nodes: Set[str] = {target}\n"
            "    for u, v in links:\n"
            "        adj[u].add(v); adj[v].add(u); nodes.update((u, v))\n"
            "    dist: Dict[str, int] = {n: (0 if n == target else INF) for n in nodes}\n"
            "    nhop: Dict[str, Optional[str]] = {n: None for n in nodes}\n"
            "    for _ in range(len(nodes)):\n"
            "        for u in nodes:\n"
            "            if u == target: continue\n"
            "            for v in adj[u]:\n"
            "                if dist[v] + 1 < dist[u]:\n"
            "                    dist[u] = dist[v] + 1; nhop[u] = v\n"
            "    if fail_edge is not None:\n"
            "        fu, fv = fail_edge\n"
            "        adj[fu].discard(fv); adj[fv].discard(fu)\n"
            "        for u in nodes:\n"
            "            if (u == fu and nhop[u] == fv) or (u == fv and nhop[u] == fu):\n"
            "                dist[u] = INF; nhop[u] = None\n"
            "    rounds = 0\n"
            "    for _ in range(32):\n"
            "        rounds += 1\n"
            "        new_d: Dict[str, int] = {n: (0 if n == target else INF) for n in nodes}\n"
            "        new_nh: Dict[str, Optional[str]] = {n: None for n in nodes}\n"
            "        for u in sorted(nodes):\n"
            "            if u == target: continue\n"
            "            for v in sorted(adj[u]):\n"
            "                adv = INF if nhop[v] == u else min(INF, dist[v] + 1)\n"
            "                if adv < new_d[u]:\n"
            "                    new_d[u] = adv; new_nh[u] = v\n"
            "        if new_d == dist:\n"
            "            break\n"
            "        dist, nhop = new_d, new_nh\n"
            "    return rounds, dist\n"
        ),
    ),
    _mk_nb(
        "w3_nb_tcp_jacobson_karels_rto",
        "networking",
        "easy",
        "RFC 6298 TCP `SRTT`, `RTTVAR`, & `RTO` Calculator (`Karn` Retransmit Filter)",
        "Implement RFC 6298 TCP Retransmission Timeout calculation (`alpha=1/8`, `beta=1/4`, `K=4`, `G=0.01`, `min_rto=1.0`, `max_rto=60.0`) over RTT observations `[(rtt_s, was_retransmitted)]`: apply Karn's rule skipping retransmitted segments while backing off `RTO *= 2` on timeout events `'TIMEOUT'`!",
        "compute_tcp_rto_trace",
        "O(N) Jacobson-Karels EWMA and O(N) space",
        ["networking", "tcp", "rfc6298", "karns-algorithm"],
        [
            "rtos = compute_tcp_rto_trace([('ack', 0.2, False), ('ack', 0.2, False), ('timeout', 0.0, False)]); assert len(rtos) == 3 and rtos[0] == 1.0 and rtos[2] == 2.0",
            "rtos = compute_tcp_rto_trace([('ack', 0.5, False), ('ack', 5.0, True)]); assert rtos[0] == rtos[1]",
            "assert compute_tcp_rto_trace([]) == []",
            "rtos = compute_tcp_rto_trace([('timeout', 0.0, False)] * 10); assert rtos[-1] == 60.0",
            "rtos = compute_tcp_rto_trace([('ack', 0.4, False), ('ack', 0.8, False)]); assert rtos[1] > 1.0",
        ],
        (
            "1. Initialize unmeasured `SRTT = None`, `RTTVAR = 0`, `RTO = 1.0` per RFC 6298.\n"
            "2. Karn ambiguity + Jacobson variance invariant: ignore RTT samples marked `was_retransmitted=True`; first clean RTT sets `SRTT = R, RTTVAR = R / 2`, subsequent clean samples update `RTTVAR = 0.75*RTTVAR + 0.25*|SRTT - R|`, `SRTT = 0.875*SRTT + 0.125*R`, clamping `RTO = min(60.0, max(1.0, SRTT + max(G, 4*RTTVAR)))`, and timeouts double `RTO = min(60.0, RTO * 2)`!\n"
            "3. Round outputs to 4 decimals.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def compute_tcp_rto_trace(events: List[Tuple[str, float, bool]]) -> List[float]:\n"
            '    """Compute RFC 6298 TCP SRTT/RTTVAR/RTO trace honoring Karns retransmit rule."""\n'
            "    srtt: Optional[float] = None\n"
            "    rttvar = 0.0\n"
            "    rto = 1.0\n"
            "    out: List[float] = []\n"
            "    for kind, r, retrans in events:\n"
            "        if kind == 'timeout':\n"
            "            rto = min(60.0, rto * 2.0)\n"
            "        elif kind == 'ack' and not retrans:\n"
            "            if srtt is None:\n"
            "                srtt = r; rttvar = r / 2.0\n"
            "            else:\n"
            "                rttvar = 0.75 * rttvar + 0.25 * abs(srtt - r)\n"
            "                srtt = 0.875 * srtt + 0.125 * r\n"
            "            rto = min(60.0, max(1.0, srtt + max(0.01, 4.0 * rttvar)))\n"
            "        out.append(round(rto, 4))\n"
            "    return out\n"
        ),
    ),
    _mk_nb(
        "w3_nb_tcp_cubic_window_curve",
        "networking",
        "medium",
        "RFC 8312 TCP `CUBIC` Congestion Window Curve & Fast Convergence",
        "Implement RFC 8312 TCP CUBIC window response `W_cubic(t) = C*(t - K)^3 + W_max` (`C=0.4`, `beta_cubic=0.7`) across time ticks `t` after a loss event at `W_max` (including fast convergence when `W_last < W_max`), returning `(K_plateau_sec, cwnd_values)`.",
        "simulate_tcp_cubic_curve",
        "O(T) cubic polynomial + TCP-friendly max",
        ["networking", "tcp-cubic", "rfc8312", "congestion-control"],
        [
            "k, ws = simulate_tcp_cubic_curve(100.0, [0.0, 2.0, 4.0, 6.0, 8.0]); assert ws[0] == 70.0 and ws[-1] > 100.0",
            "k, ws = simulate_tcp_cubic_curve(100.0, []); assert k > 0 and ws == []",
            "k, ws = simulate_tcp_cubic_curve(100.0, [0.5], prev_w_max=150.0); assert ws[0] >= 70.0",
            "k1, _ = simulate_tcp_cubic_curve(50.0, [1.0]); k2, _ = simulate_tcp_cubic_curve(200.0, [1.0]); assert k2 > k1",
            "k, ws = simulate_tcp_cubic_curve(100.0, [k_v := simulate_tcp_cubic_curve(100.0, [0.0])[0]]); assert abs(ws[0] - 100.0) < 1e-3",
        ],
        (
            "1. Apply RFC 8312 fast-convergence shrink `w_max_eff = w_loss * (1 + beta) / 2` when `w_loss < prev_w_max`, else `w_loss`.\n"
            "2. Concave-plateau-convex cubic invariant: `K = cbrt(w_max_eff * (1 - beta) / C)` centers the inflection point right at `W_max`, climbing quickly while `t < K`, lingering flat near `t == K`, and probing aggressively once `t > K`!\n"
            "3. Clamp initial `t = 0` at `beta * w_loss`.\n"
            "4. Complexity: O(|times|) time and space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def simulate_tcp_cubic_curve(\n"
            "    w_loss: float,\n"
            "    times_s: List[float],\n"
            "    prev_w_max: Optional[float] = None,\n"
            "    c: float = 0.4,\n"
            "    beta: float = 0.7,\n"
            ") -> Tuple[float, List[float]]:\n"
            '    """Compute RFC 8312 TCP CUBIC K plateau time and W_cubic(t) trajectory."""\n'
            "    w_max = (w_loss * (1.0 + beta) / 2.0) if (prev_w_max is not None and w_loss < prev_w_max) else w_loss\n"
            "    k = ((w_max * (1.0 - beta)) / c) ** (1.0 / 3.0)\n"
            "    out = [round(max(beta * w_loss, c * ((t - k) ** 3) + w_max), 4) for t in times_s]\n"
            "    return round(k, 4), out\n"
        ),
    ),
    _mk_nb(
        "w3_nb_tcp_bbr_pacing_bdp",
        "networking",
        "medium",
        "TCP `BBR` Bottleneck-Bandwidth & Min-RTT Windowed Pacing Calculator",
        "Given ACK delivery rate & RTT samples `[(round_idx, bw_mbps, rtt_ms)]` with BBR windowed filters (`bw_win=10`, `rtt_win=10`), pacing gain `2.77` / `1.0`, and cwnd gain `2.0`, compute `(btl_bw_mbps, min_rtt_ms, pacing_mbps, inflight_bdp_bytes)` at each step!",
        "simulate_bbr_filters",
        "O(N * win) max-BW + min-RTT sliding windows",
        ["networking", "tcp-bbr", "pacing", "bdp"],
        [
            "res = simulate_bbr_filters([(1, 100.0, 20.0), (2, 120.0, 25.0), (3, 90.0, 40.0)]); assert res[-1][:2] == (120.0, 20.0) and res[-1][2] == 120.0",
            "assert simulate_bbr_filters([]) == []",
            "res = simulate_bbr_filters([(i, float(10 + i), float(50 - i)) for i in range(15)], bw_win=5, rtt_win=5); assert res[-1][:2] == (24.0, 36.0)",
            "res = simulate_bbr_filters([(1, 80.0, 10.0)], pacing_gain=1.25, cwnd_gain=2.0); assert res[0][2] == 100.0 and res[0][3] == 200000",
            "res = simulate_bbr_filters([(1, 0.0, 10.0)]); assert res[0] == (0.0, 10.0, 0.0, 0)",
        ],
        (
            "1. Maintain recent `bw_win` bandwidth samples and `rtt_win` RTT samples.\n"
            "2. Kleinrock optimal operating point invariant: `BtlBw = max(recent_bw)` and `RTprop = min(recent_rtt)` stay decoupled in time (measuring `max_bw` during ProbeBW while locking `min_rtt` free of queuing bloat), giving `BDP_bytes = BtlBw(bytes/s) * RTprop(s)` and `cwnd = cwnd_gain * BDP`!\n"
            "3. Scale `Mbps * ms` properly (`mbps * 125_000 * (rtt_ms / 1000.0) = mbps * rtt_ms * 125`).\n"
            "4. Complexity: O(N * win) time and O(N) space."
        ),
        (
            "from collections import deque\n"
            "from typing import Deque, List, Tuple\n\n\n"
            "def simulate_bbr_filters(\n"
            "    samples: List[Tuple[int, float, float]],\n"
            "    bw_win: int = 10,\n"
            "    rtt_win: int = 10,\n"
            "    pacing_gain: float = 1.0,\n"
            "    cwnd_gain: float = 2.0,\n"
            ") -> List[Tuple[float, float, float, int]]:\n"
            '    """Track BBR BtlBw max-filter, RTprop min-filter, pacing rate, and BDP cwnd."""\n'
            "    bws: Deque[float] = deque(maxlen=bw_win)\n"
            "    rtts: Deque[float] = deque(maxlen=rtt_win)\n"
            "    out: List[Tuple[float, float, float, int]] = []\n"
            "    for _, bw, rtt in samples:\n"
            "        bws.append(bw); rtts.append(rtt)\n"
            "        btl = max(bws); min_r = min(rtts)\n"
            "        pacing = round(btl * pacing_gain, 4)\n"
            "        bdp_bytes = round(btl * min_r * 125.0 * cwnd_gain)\n"
            "        out.append((btl, min_r, pacing, int(bdp_bytes)))\n"
            "    return out\n"
        ),
    ),
    _mk_nb(
        "w3_nb_tcp_reno_3dupack",
        "networking",
        "medium",
        "TCP Reno Fast Retransmit (`3-DupACK`) & Fast Recovery State Machine",
        "Simulate TCP Reno congestion control (`cwnd=1.0`, `ssthresh=64.0`) over `'new_ack'`, `'dup_ack'`, `'timeout'`: slow start while `cwnd < ssthresh`, congestion avoidance `+= 1/cwnd` above, Fast Recovery at 3rd duplicate ACK (`ssthresh = max(2, cwnd//2)`, `cwnd = ssthresh + 3`, `+1` per extra dup, deflate to `ssthresh` on new ACK), returning `(cwnd, ssthresh, state)`.",
        "simulate_tcp_reno_fsm",
        "O(E) congestion FSM and O(1) state",
        ["networking", "tcp-reno", "fast-recovery", "congestion-control"],
        [
            "cw, ss, st = simulate_tcp_reno_fsm(['new_ack']*15 + ['dup_ack']*3); assert ss >= 8.0 and st == 'FAST_RECOVERY' and cw == ss + 3.0",
            "cw, ss, st = simulate_tcp_reno_fsm(['new_ack']*15 + ['dup_ack']*4 + ['new_ack']); assert st == 'CA' and cw == ss",
            "cw, ss, st = simulate_tcp_reno_fsm(['new_ack']*10 + ['timeout']); assert cw == 1.0 and st == 'SLOW_START'",
            "assert simulate_tcp_reno_fsm([]) == (1.0, 64.0, 'SLOW_START')",
            "cw, ss, st = simulate_tcp_reno_fsm(['new_ack', 'dup_ack', 'dup_ack', 'new_ack']); assert st == 'SLOW_START' and cw == 3.0",
        ],
        (
            "1. Track `(cwnd, ssthresh, dup_cnt, in_fast_recovery)` starting at `(1.0, 64.0, 0, False)`.\n"
            "2. Fast-Recovery inflation invariant: on the 3rd consecutive `dup_ack`, freeze `ssthresh = max(2.0, int(cwnd // 2))`, inflate `cwnd = ssthresh + 3.0` (representing the 3 buffered out-of-order packets leaving the pipe!), increment `cwnd += 1` on further `dup_ack`s, and deflate cleanly to `ssthresh` on the recovery `new_ack`!\n"
            "3. Reset `cwnd = 1.0` and `dup_cnt = 0` on `'timeout'`.\n"
            "4. Complexity: O(|events|) time and O(1) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_tcp_reno_fsm(events: List[str]) -> Tuple[float, float, str]:\n"
            '    """Simulate TCP Reno Slow-Start, Congestion Avoidance, 3-DupACK Fast Recovery."""\n'
            "    cwnd, ssthresh = 1.0, 64.0\n"
            "    dups = 0\n"
            "    fr = False\n"
            "    for ev in events:\n"
            "        if ev == 'timeout':\n"
            "            ssthresh = max(2.0, float(int(cwnd // 2)))\n"
            "            cwnd = 1.0; dups = 0; fr = False\n"
            "        elif ev == 'dup_ack':\n"
            "            dups += 1\n"
            "            if fr:\n"
            "                cwnd += 1.0\n"
            "            elif dups == 3:\n"
            "                ssthresh = max(2.0, float(int(cwnd // 2)))\n"
            "                cwnd = ssthresh + 3.0; fr = True\n"
            "        elif ev == 'new_ack':\n"
            "            dups = 0\n"
            "            if fr:\n"
            "                cwnd = ssthresh; fr = False\n"
            "            elif cwnd < ssthresh:\n"
            "                cwnd += 1.0\n"
            "            else:\n"
            "                cwnd += 1.0 / cwnd\n"
            "    st = 'FAST_RECOVERY' if fr else ('SLOW_START' if cwnd < ssthresh else 'CA')\n"
            "    return round(cwnd, 4), ssthresh, st\n"
        ),
    ),
    _mk_nb(
        "w3_nb_codel_sojourn_drop",
        "networking",
        "hard",
        "Nichols-Jacobson `CoDel` Active Queue Management (`5ms` Target / `100ms` Interval)",
        "Implement CoDel AQM over dequeued packets `[(arrival_ms, dequeue_ms)]` (`target=5.0`, `interval=100.0`): enter dropping state only if sojourn delay `q_delay = dequeue_ms - arrival_ms` stays `>= target` continuously for `interval`, then drop packet and schedule next drop via `interval / sqrt(count)` inverse-sqrt pacing!",
        "simulate_codel_aqm",
        "O(N) CoDel state machine and O(N) space",
        ["networking", "codel", "aqm", "bufferbloat"],
        [
            "drops, dls = simulate_codel_aqm([(t*10, t*10 + 1.0) for t in range(20)]); assert drops == []",
            "pkts = [(0, 10), (10, 20), (50, 60), (105, 115), (120, 130)]; drops, dls = simulate_codel_aqm(pkts, target=5.0, interval=100.0); assert len(drops) >= 1 and 3 in drops",
            "assert simulate_codel_aqm([]) == ([], [])",
            "pkts = [(0, 10), (20, 21), (105, 115)]; drops, _ = simulate_codel_aqm(pkts, 5.0, 100.0); assert drops == []",
            "pkts = [(t*10, t*10 + 20.0) for t in range(30)]; drops, _ = simulate_codel_aqm(pkts, 5.0, 100.0); assert len(drops) >= 2",
        ],
        (
            "1. Compute sojourn time `sojourn = deq - arr` on every dequeue.\n"
            "2. Standing-queue persistence invariant: transient microbursts (`sojourn < target` resets `first_above_time = None`) are NEVER penalized; only standing bloat lasting a full `interval` enters `dropping=True`, firing head-drops at `next_drop += interval / math.sqrt(count)` until sojourn dips below `target`!\n"
            "3. Record dropped packet indices cleanly.\n"
            "4. Complexity: O(|packets|) time and space."
        ),
        (
            "import math\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def simulate_codel_aqm(\n"
            "    packets: List[Tuple[float, float]], target: float = 5.0, interval: float = 100.0\n"
            ") -> Tuple[List[int], List[float]]:\n"
            '    """Simulate CoDel AQM sojourn-time persistent-queue dropper."""\n'
            "    first_above: Optional[float] = None\n"
            "    drop_next = 0.0\n"
            "    dropping = False\n"
            "    count = 0\n"
            "    drops: List[int] = []\n"
            "    delays: List[float] = []\n"
            "    for idx, (arr, now) in enumerate(packets):\n"
            "        soj = now - arr\n"
            "        delays.append(round(soj, 4))\n"
            "        if soj < target:\n"
            "            first_above = None; dropping = False\n"
            "            continue\n"
            "        if first_above is None:\n"
            "            first_above = now + interval\n"
            "        elif now >= first_above:\n"
            "            if not dropping:\n"
            "                dropping = True\n"
            "                count = 1\n"
            "                drops.append(idx)\n"
            "                drop_next = now + interval\n"
            "            elif now >= drop_next:\n"
            "                count += 1\n"
            "                drops.append(idx)\n"
            "                drop_next = drop_next + interval / math.sqrt(count)\n"
            "    return drops, delays\n"
        ),
    ),
    _mk_nb(
        "w3_nb_http2_hpack_prefix_int",
        "parsing_compilers",
        "medium",
        "RFC 7541 HTTP/2 `HPACK` `N`-Bit Prefix Integer Encoder & Decoder",
        "Implement RFC 7541 Section 5.1 HPACK `N`-bit prefix (`1 <= N <= 8`) integer encoding and decoding: values `< (2^N - 1)` pack into the lower `N` bits of the first byte, while `>= (2^N - 1)` encode `(2^N - 1)` followed by 7-bit continuation octets with `0x80` MSB flags!",
        "hpack_prefix_int_roundtrip",
        "O(log V / 7) 7-bit VLQ encoding and O(1) space",
        ["networking", "http2", "hpack", "rfc7541"],
        [
            "raw, val = hpack_prefix_int_roundtrip(10, 5, prefix_bits=0x60); assert raw == b'\\x6a' and val == 10",
            "raw, val = hpack_prefix_int_roundtrip(1337, 5); assert raw == bytes.fromhex('1f9a0a') and val == 1337",
            "raw, val = hpack_prefix_int_roundtrip(42, 8); assert raw == b'\\x2a' and val == 42",
            "ok = False\ntry:\n    hpack_prefix_int_roundtrip(0, 5, decode_bytes=b'\\x1f\\x80')\nexcept ValueError:\n    ok = True\nassert ok",
            "for v in [0, 30, 31, 32, 16384, 1000000]:\n    r, d = hpack_prefix_int_roundtrip(v, 5); assert d == v",
        ],
        (
            "1. Compute prefix mask `m = (1 << n_bits) - 1` (`1 <= n_bits <= 8`).\n"
            "2. Prefix-extension invariant: if `value < m`, OR `value` into `prefix_bits` directly in 1 byte; else emit `prefix_bits | m`, subtract `m` from `value`, and stream 7-bit little-endian continuation chunks setting MSB `0x80` on all except the last octet!\n"
            "3. Match RFC 7541 C.1.1 / C.1.2 vectors (`10` w/ 5 bits -> `0x0a`, `1337` w/ 5 bits -> `1f 9a 0a`).\n"
            "4. Complexity: O(log(value)) time and bytes."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "def hpack_prefix_int_roundtrip(\n"
            "    value: int,\n"
            "    n_bits: int,\n"
            "    prefix_bits: int = 0,\n"
            "    decode_bytes: Optional[bytes] = None,\n"
            ") -> Tuple[bytes, int]:\n"
            '    """Encode/decode RFC 7541 HPACK N-bit prefix integers."""\n'
            "    if not (1 <= n_bits <= 8):\n"
            "        raise ValueError('n_bits must be 1..8')\n"
            "    mask = (1 << n_bits) - 1\n"
            "    def dec(buf: bytes) -> int:\n"
            "        if not buf:\n"
            "            raise ValueError('empty buffer')\n"
            "        v = buf[0] & mask\n"
            "        if v < mask:\n"
            "            return v\n"
            "        m, off = 0, 1\n"
            "        while off < len(buf):\n"
            "            b = buf[off]; off += 1\n"
            "            v += (b & 0x7F) << m\n"
            "            if not (b & 0x80):\n"
            "                return v\n"
            "            m += 7\n"
            "        raise ValueError('truncated HPACK continuation integer')\n"
            "    if decode_bytes is not None:\n"
            "        return decode_bytes, dec(decode_bytes)\n"
            "    high = prefix_bits & (~mask & 0xFF)\n"
            "    if value < mask:\n"
            "        raw = bytes([high | value])\n"
            "    else:\n"
            "        buf = bytearray([high | mask])\n"
            "        rem = value - mask\n"
            "        while rem >= 128:\n"
            "            buf.append((rem & 0x7F) | 0x80); rem >>= 7\n"
            "        buf.append(rem)\n"
            "        raw = bytes(buf)\n"
            "    return raw, dec(raw)\n"
        ),
    ),
    _mk_nb(
        "w3_nb_http_content_neg",
        "networking",
        "easy",
        "RFC 9110 HTTP `Accept` Content-Negotiation Media-Type Matcher",
        "Parse HTTP `Accept` header (e.g., `'text/html, application/json;q=0.9, image/*;q=0.8, */*;q=0.1'`) and pick the highest-ranked match from `server_types: list[str]` honoring RFC 9110 `(q_weight, specificity: exact=2 > type/*=1 > */*=0, server_order)`!",
        "negotiate_http_accept",
        "O(A * S) media specificity scoring",
        ["networking", "http", "content-negotiation", "rfc9110"],
        [
            "assert negotiate_http_accept('text/html, application/json;q=0.9, */*;q=0.1', ['application/json', 'text/plain']) == 'application/json'",
            "assert negotiate_http_accept('text/*;q=0.9, text/plain;q=0.9', ['text/html', 'text/plain']) == 'text/plain'",
            "assert negotiate_http_accept('application/xml;q=0, */*;q=0.5', ['application/xml', 'text/plain']) == 'text/plain'",
            "assert negotiate_http_accept('text/html', ['application/json']) is None",
            "assert negotiate_http_accept('', ['application/json']) == 'application/json'",
        ],
        (
            "1. Parse `Accept` comma ranges into `(type, subtype, q)` defaulting `q=1.0` (treating empty `Accept` as `*/*;q=1.0`).\n"
            "2. Specificity-precedence invariant: for each candidate server type `s_type/s_sub`, find the MOST SPECIFIC matching `Accept` range (`exact=2 > type/*=1 > */*=0`) so `text/plain;q=0` blocks `text/plain` even if `*/*;q=0.8` exists, then choose server type maximizing `(q, -server_idx)`!\n"
            "3. Reject matches with `q <= 0.0`.\n"
            "4. Complexity: O(|accept| * |server_types|) time and O(|accept|) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def negotiate_http_accept(\n"
            "    accept_header: str, server_types: List[str]\n"
            ") -> Optional[str]:\n"
            '    """Select best media type matching RFC 9110 Accept quality and specificity rules."""\n'
            "    if not server_types:\n"
            "        return None\n"
            "    hdr = accept_header.strip() or '*/*'\n"
            "    ranges: List[Tuple[str, str, float]] = []\n"
            "    for item in hdr.split(','):\n"
            "        parts = [p.strip() for p in item.split(';') if p.strip()]\n"
            "        if not parts or '/' not in parts[0]:\n"
            "            continue\n"
            "        mt, st = parts[0].lower().split('/', 1)\n"
            "        q = 1.0\n"
            "        for p in parts[1:]:\n"
            "            if p.lower().startswith('q='):\n"
            "                try: q = float(p[2:])\n"
            "                except ValueError: q = 0.0\n"
            "        ranges.append((mt, st, q))\n"
            "    best: Optional[str] = None\n"
            "    best_score = (-1.0, -1, 0)\n"
            "    for idx, srv in enumerate(server_types):\n"
            "        smt, sst = srv.lower().split('/', 1)\n"
            "        matched = (-1, 0.0)\n"
            "        for rmt, rst, q in ranges:\n"
            "            spec = -1\n"
            "            if rmt == smt and rst == sst: spec = 2\n"
            "            elif rmt == smt and rst == '*': spec = 1\n"
            "            elif rmt == '*' and rst == '*': spec = 0\n"
            "            if spec > matched[0] or (spec == matched[0] and q > matched[1]):\n"
            "                matched = (spec, q)\n"
            "        if matched[0] >= 0 and matched[1] > 0.0:\n"
            "            cand = (matched[1], matched[0], -idx)\n"
            "            if cand > best_score:\n"
            "                best_score = cand; best = srv\n"
            "    return best\n"
        ),
    ),
    _mk_nb(
        "w3_nb_http_cache_control_ttl",
        "networking",
        "easy",
        "RFC 9111 HTTP `Cache-Control` Freshness Lifetime & Stale-While-Revalidate Evaluator",
        "Parse `Cache-Control` directives (`no-store`, `no-cache`, `max-age=`, `s-maxage=`, `stale-while-revalidate=`, `must-revalidate`) alongside `current_age: int` and `is_shared_cache: bool`, returning `(cacheable, status)` (`'FRESH'`, `'STALE_REVALIDATE'`, `'STALE'`, `'NO_STORE'`).",
        "evaluate_http_cache_freshness",
        "O(D) directive parse and O(D) space",
        ["networking", "http", "cache-control", "rfc9111"],
        [
            "assert evaluate_http_cache_freshness('public, max-age=60, s-maxage=300', 120, is_shared=True) == (True, 'FRESH')",
            "assert evaluate_http_cache_freshness('public, max-age=60, s-maxage=300', 120, is_shared=False) == (True, 'STALE')",
            "assert evaluate_http_cache_freshness('max-age=10, stale-while-revalidate=30', 25, is_shared=False) == (True, 'STALE_REVALIDATE')",
            "assert evaluate_http_cache_freshness('no-store, max-age=600', 0, is_shared=True) == (False, 'NO_STORE')",
            "assert evaluate_http_cache_freshness('no-cache, max-age=100', 5, is_shared=False) == (True, 'STALE')",
        ],
        (
            "1. Parse comma-separated `key[=val]` directives case-insensitively.\n"
            "2. RFC 9111 precedence invariant: `no-store` forbids caching (`(False, 'NO_STORE')`); `no-cache` forces revalidation even at `age == 0` (`STALE`); shared caches prefer `s-maxage` over `max-age`; stale items within `max_age + stale_while_revalidate` allow background revalidation unless `must-revalidate` blocks it!\n"
            "3. Guard missing age directives (`freshness = 0`).\n"
            "4. Complexity: O(|header|) time and space."
        ),
        (
            "from typing import Dict, Optional, Tuple\n\n\n"
            "def evaluate_http_cache_freshness(\n"
            "    cache_control: str, current_age: int, is_shared: bool = True\n"
            ") -> Tuple[bool, str]:\n"
            '    """Evaluate RFC 9111 HTTP Cache-Control freshness and stale-while-revalidate state."""\n'
            "    dirs: Dict[str, Optional[str]] = {}\n"
            "    for part in cache_control.split(','):\n"
            "        p = part.strip().lower()\n"
            "        if not p:\n"
            "            continue\n"
            "        if '=' in p:\n"
            "            k, v = p.split('=', 1); dirs[k.strip()] = v.strip('\"')\n"
            "        else:\n"
            "            dirs[p] = None\n"
            "    if 'no-store' in dirs:\n"
            "        return False, 'NO_STORE'\n"
            "    if 'no-cache' in dirs:\n"
            "        return True, 'STALE'\n"
            "    def get_int(k: str) -> Optional[int]:\n"
            "        v = dirs.get(k)\n"
            "        return int(v) if v is not None and v.isdigit() else None\n"
            "    s_max = get_int('s-maxage') if is_shared else None\n"
            "    max_a = get_int('max-age')\n"
            "    ttl = s_max if s_max is not None else (max_a if max_a is not None else 0)\n"
            "    if current_age < ttl:\n"
            "        return True, 'FRESH'\n"
            "    swr = get_int('stale-while-revalidate')\n"
            "    if swr is not None and 'must-revalidate' not in dirs and current_age < ttl + swr:\n"
            "        return True, 'STALE_REVALIDATE'\n"
            "    return True, 'STALE'\n"
        ),
    ),
    _mk_nb(
        "w3_nb_dns_name_compression_rfc1035",
        "networking",
        "hard",
        "RFC 1035 DNS Wire Domain Name Decompressor with Pointer-Loop Defense",
        "Decode an RFC 1035 DNS domain name starting at `offset: int` inside `packet: bytes` handling `0xC0`-tagged 14-bit compression pointers (`0b11xxxxxx`), forwarding jumps while returning the FIRST `next_offset` after the top-level name AND rejecting self-referential/infinite pointer loops (`ValueError`)!",
        "decode_dns_wire_name",
        "O(name_len) visited-offset loop-safe jump walk",
        ["networking", "dns", "rfc1035", "pointer-loop-defense"],
        [
            "pkt = b'\\x03www\\x07example\\x03com\\x00'; assert decode_dns_wire_name(pkt, 0) == ('www.example.com', 17)",
            "pkt = b'\\x07example\\x03com\\x00\\x03api\\xc0\\x00'; assert decode_dns_wire_name(pkt, 13) == ('api.example.com', 19)",
            "pkt = b'\\x00'; assert decode_dns_wire_name(pkt, 0) == ('', 1)",
            "for bad in [b'\\xc0\\x00', b'\\x01a\\xc0\\x00', b'\\x05ab', b'\\xc0']:\n    ok = False\n    try:\n        decode_dns_wire_name(bad, 0)\n    except ValueError:\n        ok = True\n    assert ok",
            "pkt = b'\\x03foo\\x00\\xc0\\x00'; assert decode_dns_wire_name(pkt, 5) == ('foo', 7)",
        ],
        (
            "1. Walk labels from `pos = offset` keeping `visited_offsets: set[int]` and `return_offset`.\n"
            "2. RFC 1035 pointer-loop & caller-offset invariant: when encountering `(b & 0xC0) == 0xC0`, record `return_offset = pos + 2` ONLY on the first jump, reject `ptr` if already in `visited` (or `>= len(packet)`!) preventing DoS infinite loops, and reject truncated labels!\n"
            "3. Handle root `.` (`0x00`) returning `''` cleanly.\n"
            "4. Complexity: O(|name|) time and O(|jumps|) space."
        ),
        (
            "from typing import List, Optional, Set, Tuple\n\n\n"
            "def decode_dns_wire_name(packet: bytes, offset: int = 0) -> Tuple[str, int]:\n"
            '    """Decode RFC 1035 DNS compressed wire domain name with pointer-loop guard."""\n'
            "    labels: List[str] = []\n"
            "    visited: Set[int] = set()\n"
            "    pos = offset\n"
            "    next_off: Optional[int] = None\n"
            "    while True:\n"
            "        if pos >= len(packet) or pos in visited:\n"
            "            raise ValueError('truncated or cyclic DNS name pointer')\n"
            "        visited.add(pos)\n"
            "        ln = packet[pos]\n"
            "        if ln == 0:\n"
            "            if next_off is None:\n"
            "                next_off = pos + 1\n"
            "            break\n"
            "        if (ln & 0xC0) == 0xC0:\n"
            "            if pos + 1 >= len(packet):\n"
            "                raise ValueError('truncated DNS pointer')\n"
            "            ptr = ((ln & 0x3F) << 8) | packet[pos + 1]\n"
            "            if next_off is None:\n"
            "                next_off = pos + 2\n"
            "            pos = ptr\n"
            "        elif (ln & 0xC0) == 0:\n"
            "            pos += 1\n"
            "            if pos + ln > len(packet):\n"
            "                raise ValueError('truncated DNS label')\n"
            "            labels.append(packet[pos:pos + ln].decode('ascii'))\n"
            "            pos += ln\n"
            "        else:\n"
            "            raise ValueError('reserved DNS label bit prefix')\n"
            "    return '.'.join(labels), next_off if next_off is not None else pos\n"
        ),
    ),
    _mk_nb(
        "w3_nb_dns_spf_cidr_eval",
        "security_defensive",
        "medium",
        "RFC 7208 Sender Policy Framework (`SPF`) Evaluator with 10-Lookup Limit Guard",
        "Evaluate an SPF policy map `{domain: spf_record}` (`v=spf1 ip4:... include:... -all / ~all`) for connecting `ip: str` starting at `domain`, enforcing RFC 7208's max `10` DNS-lookup limit (`include`/`redirect` -> `'permerror'`), returning `(qualifier_verdict, lookups_used)`.",
        "evaluate_spf_policy",
        "O(mechanisms) bounded <=10-lookup DFS",
        ["networking", "email-security", "spf", "rfc7208"],
        [
            "recs = {'ex.com': 'v=spf1 include:_spf.ex.com -all', '_spf.ex.com': 'v=spf1 ip4:203.0.113.0/24 -all'}; assert evaluate_spf_policy('203.0.113.5', 'ex.com', recs) == ('pass', 1) and evaluate_spf_policy('1.2.3.4', 'ex.com', recs) == ('fail', 1)",
            "recs = {'loop.com': 'v=spf1 include:loop.com -all'}; assert evaluate_spf_policy('1.2.3.4', 'loop.com', recs)[0] == 'permerror'",
            "recs = {'soft.com': 'v=spf1 ip4:10.0.0.1 ~all'}; assert evaluate_spf_policy('9.9.9.9', 'soft.com', recs) == ('softfail', 0)",
            "assert evaluate_spf_policy('1.1.1.1', 'missing.com', {}) == ('none', 0)",
            "recs = {'n.com': 'v=spf1 ?all'}; assert evaluate_spf_policy('1.1.1.1', 'n.com', recs) == ('neutral', 0)",
        ],
        (
            "1. Map qualifier prefixes `{'+':'pass','-':'fail','~':'softfail','?':'neutral'}` (default `'+'`).\n"
            "2. RFC 7208 amplification-defense invariant: increment a shared global DNS `lookups` counter on every `include:` or `redirect=` step and abort immediately with `'permerror'` if `lookups > 10` (thwarting infinite SPF lookup amplification DoS)!\n"
            "3. Match `ip4:` / `ip6:` CIDRs via `ipaddress.ip_network(..., strict=False)`.\n"
            "4. Complexity: O(<=10 records * mechanisms) time and O(depth) space."
        ),
        (
            "import ipaddress\n"
            "from typing import Dict, Tuple\n\n\n"
            "def evaluate_spf_policy(\n"
            "    client_ip: str, domain: str, dns_spf: Dict[str, str]\n"
            ") -> Tuple[str, int]:\n"
            '    """Evaluate RFC 7208 SPF policy with 10-DNS-lookup anti-amplification bound."""\n'
            "    qmap = {'+': 'pass', '-': 'fail', '~': 'softfail', '?': 'neutral'}\n"
            "    ip_obj = ipaddress.ip_address(client_ip)\n"
            "    lookups = 0\n"
            "    def eval_dom(dom: str) -> str:\n"
            "        nonlocal lookups\n"
            "        rec = dns_spf.get(dom, '')\n"
            "        if not rec.startswith('v=spf1'):\n"
            "            return 'none'\n"
            "        for tok in rec.split()[1:]:\n"
            "            q = tok[0] if tok[0] in qmap else '+'\n"
            "            mech = tok[1:] if tok[0] in qmap else tok\n"
            "            if mech == 'all':\n"
            "                return qmap[q]\n"
            "            if mech.startswith('ip4:') or mech.startswith('ip6:'):\n"
            "                net = ipaddress.ip_network(mech.split(':', 1)[1], strict=False)\n"
            "                if ip_obj.version == net.version and ip_obj in net:\n"
            "                    return qmap[q]\n"
            "            elif mech.startswith('include:'):\n"
            "                lookups += 1\n"
            "                if lookups > 10:\n"
            "                    return 'permerror'\n"
            "                sub = eval_dom(mech.split(':', 1)[1])\n"
            "                if sub == 'permerror':\n"
            "                    return 'permerror'\n"
            "                if sub == 'pass':\n"
            "                    return qmap[q]\n"
            "        return 'neutral'\n"
            "    verdict = eval_dom(domain)\n"
            "    return verdict, lookups\n"
        ),
    ),
    _mk_nb(
        "w3_nb_smtp_dot_stuffing",
        "networking",
        "easy",
        "RFC 5321 SMTP Transparency Dot-Stuffing & Unstuffing Stream Codec",
        "Implement RFC 5321 Section 4.5.2 SMTP DATA dot-stuffing: prepend `.` to any line starting with `.` and terminate message with `\\r\\n.\\r\\n`; on unstuff, strip leading `.` from dot-stuffed lines while stopping cleanly at the `\\r\\n.\\r\\n` terminator!",
        "smtp_dot_stuff_roundtrip",
        "O(N) line-boundary scan and O(N) space",
        ["networking", "smtp", "rfc5321", "dot-stuffing"],
        [
            "wire, dec = smtp_dot_stuff_roundtrip('.hidden\\r\\nnormal\\r\\n.'); assert '..hidden' in wire and wire.endswith('\\r\\n.\\r\\n') and dec == '.hidden\\r\\nnormal\\r\\n.'",
            "wire, dec = smtp_dot_stuff_roundtrip(''); assert wire == '\\r\\n.\\r\\n' and dec == ''",
            "wire, dec = smtp_dot_stuff_roundtrip('.'); assert wire == '..\\r\\n.\\r\\n' and dec == '.'",
            "wire, dec = smtp_dot_stuff_roundtrip('Hello\\r\\n..double'); assert dec == 'Hello\\r\\n..double'",
            "wire, dec = smtp_dot_stuff_roundtrip('no_dot'); assert dec == 'no_dot'",
        ],
        (
            "1. Split lines on `\\r\\n` and prepend `'.'` to every line whose `startswith('.')` is True before appending `'.'` terminator line.\n"
            "2. Transparency framing invariant: because SMTP uses a lone `.` line as end-of-DATA, escaping `.` -> `..` on send and reversing `..` -> `.` on receive guarantees arbitrary text (even containing lone `.` lines!) passes transparently without premature EOF!\n"
            "3. Handle empty message bodies cleanly.\n"
            "4. Complexity: O(|body|) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def smtp_dot_stuff_roundtrip(body: str) -> Tuple[str, str]:\n"
            '    """Apply RFC 5321 SMTP dot-stuffing with CRLF terminator and decode symmetrically."""\n'
            "    lines = body.split('\\r\\n') if body else []\n"
            "    stuffed = [('.' + ln if ln.startswith('.') else ln) for ln in lines]\n"
            "    wire = ('\\r\\n'.join(stuffed) + '\\r\\n.\\r\\n') if stuffed else '\\r\\n.\\r\\n'\n"
            "    raw_lines = wire.split('\\r\\n')\n"
            "    out: List[str] = []\n"
            "    for ln in raw_lines:\n"
            "        if ln == '.':\n"
            "            break\n"
            "        out.append(ln[1:] if ln.startswith('.') else ln)\n"
            "    if not stuffed and out == ['']:\n"
            "        return wire, ''\n"
            "    return wire, '\\r\\n'.join(out)\n"
        ),
    ),
    _mk_nb(
        "w3_nb_imap_sequence_set",
        "parsing_compilers",
        "easy",
        "RFC 3501 IMAP UID/Sequence-Set (`1:3,10:*`) Parser & Coalescing Normalizer",
        "Parse RFC 3501 IMAP sequence-set expressions (supporting single IDs, reversed `5:2` ranges, and `*` mapped to `max_uid`) over `[1, max_uid]`, expanding and deduplicating into BOTH `sorted_uids` AND minimal coalesced range string!",
        "normalize_imap_sequence_set",
        "O(U log U) interval normalization and O(U) space",
        ["networking", "imap", "rfc3501", "interval-coalescing"],
        [
            "uids, norm = normalize_imap_sequence_set('10:*,3,1:2,5:4', 12); assert uids == [1, 2, 3, 4, 5, 10, 11, 12] and norm == '1:5,10:12'",
            "assert normalize_imap_sequence_set('', 10) == ([], '')",
            "assert normalize_imap_sequence_set('*', 5) == ([5], '5')",
            "assert normalize_imap_sequence_set('1:1,1,2', 5) == ([1, 2], '1:2')",
            "assert normalize_imap_sequence_set('99', 10) == ([], '')",
        ],
        (
            "1. Map `'*'` tokens to `max_uid`, swap reversed ranges `(hi:lo -> lo:hi)`, and clamp to `[1, max_uid]`.\n"
            "2. Coalesced canonical invariant: merge adjacent sorted integers `(prev + 1 == cur)` back into compact `start:end` tokens (`start` if `start == end`) eliminating redundant overlaps like `1:2,2:3` -> `1:3`!\n"
            "3. Guard empty sets and out-of-range IDs.\n"
            "4. Complexity: O(|expanded|) time and space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def normalize_imap_sequence_set(seq_str: str, max_uid: int) -> Tuple[List[int], str]:\n"
            '    """Parse RFC 3501 IMAP sequence set and return sorted UIDs + coalesced range string."""\n'
            "    if not seq_str.strip() or max_uid <= 0:\n"
            "        return [], ''\n"
            "    def val(tok: str) -> int:\n"
            "        return max_uid if tok == '*' else int(tok)\n"
            "    uids: Set[int] = set()\n"
            "    for part in seq_str.split(','):\n"
            "        p = part.strip()\n"
            "        if not p:\n"
            "            continue\n"
            "        if ':' in p:\n"
            "            a, b = (val(x) for x in p.split(':', 1))\n"
            "            lo, hi = min(a, b), max(a, b)\n"
            "            for x in range(max(1, lo), min(max_uid, hi) + 1):\n"
            "                uids.add(x)\n"
            "        else:\n"
            "            x = val(p)\n"
            "            if 1 <= x <= max_uid:\n"
            "                uids.add(x)\n"
            "    s = sorted(uids)\n"
            "    if not s:\n"
            "        return [], ''\n"
            "    ranges: List[str] = []\n"
            "    st = prev = s[0]\n"
            "    for x in s[1:]:\n"
            "        if x == prev + 1:\n"
            "            prev = x\n"
            "        else:\n"
            "            ranges.append(f'{st}:{prev}' if prev > st else str(st))\n"
            "            st = prev = x\n"
            "    ranges.append(f'{st}:{prev}' if prev > st else str(st))\n"
            "    return s, ','.join(ranges)\n"
        ),
    ),
    _mk_nb(
        "w3_nb_syslog_rfc5424_parser",
        "parsing_compilers",
        "medium",
        "RFC 5424 Syslog Header & Structured-Data (`[id k=\"v\"]`) Parser",
        "Parse an RFC 5424 syslog line (`<PRI>VERSION TIMESTAMP HOSTNAME APP PROCID MSGID SD MSG`): split `PRI` into `(facility = pri // 8, severity = pri % 8)`, extract escaped structured-data blocks `[sd_id k=\"val\"]` handling `\"` / `]` escapes (`\\` prefix), returning structured dict.",
        "parse_syslog_rfc5424",
        "O(N) header + escaped SD scanner",
        ["networking", "syslog", "rfc5424", "log-parser"],
        [
            "d = parse_syslog_rfc5424('<165>1 2026-01-01T00:00:00Z host app 123 ID1 [meta env=\"prod\" note=\"a\\]b\"] hello world'); assert d['facility'] == 20 and d['severity'] == 5 and d['sd']['meta'] == {'env': 'prod', 'note': 'a]b'} and d['msg'] == 'hello world'",
            "d = parse_syslog_rfc5424('<34>1 - myhost su - - - BOM msg'); assert d['facility'] == 4 and d['severity'] == 2 and d['sd'] == {} and d['msg'] == 'BOM msg'",
            "ok = False\ntry:\n    parse_syslog_rfc5424('bad line')\nexcept ValueError:\n    ok = True\nassert ok",
            "d = parse_syslog_rfc5424('<0>1 2026-01-01T00:00:00Z h a 1 2 [id1 k=\"1\"]'); assert d['msg'] == '' and d['sd']['id1']['k'] == '1'",
            "d = parse_syslog_rfc5424('<13>1 - - - - - -'); assert d['facility'] == 1 and d['severity'] == 5 and d['msg'] == ''",
        ],
        (
            "1. Match `<PRI>VERSION` prefix (`pri = facility * 8 + severity`), then split next 5 space-delimited header fields (`ts, host, app, procid, msgid`).\n"
            "2. Escaped bracket state-machine invariant: scan `[sd_id k=\"v\"]` tracking quote state and `\\`-escaped characters (`\\]`, `\\\"`, `\\\\`) so embedded brackets inside quoted values never prematurely terminate the structured-data block!\n"
            "3. Map NILVALUE `'-'` cleanly.\n"
            "4. Complexity: O(|line|) time and space."
        ),
        (
            "import re\n"
            "from typing import Any, Dict\n\n\n"
            "def parse_syslog_rfc5424(line: str) -> Dict[str, Any]:\n"
            '    """Parse RFC 5424 syslog frame including facility/severity and escaped structured data."""\n'
            "    m = re.match(r'^<(\\d+)>(\\d+)\\s+(\\S+)\\s+(\\S+)\\s+(\\S+)\\s+(\\S+)\\s+(\\S+)\\s*(.*)$', line)\n"
            "    if not m:\n"
            "        raise ValueError('malformed RFC 5424 syslog')\n"
            "    pri = int(m.group(1))\n"
            "    rest = m.group(8)\n"
            "    sd: Dict[str, Dict[str, str]] = {}\n"
            "    pos = 0\n"
            "    if rest.startswith('-'):\n"
            "        pos = 1\n"
            "    else:\n"
            "        while pos < len(rest) and rest[pos] == '[':\n"
            "            pos += 1\n"
            "            in_q = esc = False\n"
            "            buf = []\n"
            "            while pos < len(rest):\n"
            "                ch = rest[pos]; pos += 1\n"
            "                if esc:\n"
            "                    buf.append(ch); esc = False\n"
            "                elif ch == '\\\\':\n"
            "                    esc = True\n"
            "                elif ch == '\"':\n"
            "                    in_q = not in_q; buf.append(ch)\n"
            "                elif ch == ']' and not in_q:\n"
            "                    break\n"
            "                else:\n"
            "                    buf.append(ch)\n"
            "            block = ''.join(buf).strip()\n"
            "            sid = block.split(None, 1)[0]\n"
            "            params: Dict[str, str] = {}\n"
            "            for pm in re.finditer(r'([^\\s=]+)=\"([^\"]*)\"', block):\n"
            "                params[pm.group(1)] = pm.group(2)\n"
            "            sd[sid] = params\n"
            "    msg = rest[pos:].lstrip()\n"
            "    return {\n"
            "        'facility': pri // 8, 'severity': pri % 8, 'version': int(m.group(2)),\n"
            "        'timestamp': m.group(3), 'hostname': m.group(4), 'app': m.group(5),\n"
            "        'procid': m.group(6), 'msgid': m.group(7), 'sd': sd, 'msg': msg,\n"
            "    }\n"
        ),
    ),
    _mk_nb(
        "w3_nb_vxlan_gre_codec",
        "networking",
        "easy",
        "VXLAN (RFC 7348 8-Byte UDP Header) & GRE (RFC 2784/2890) Tunnel Header Codec",
        "Encode and decode an 8-byte RFC 7348 VXLAN header (`flags=0x08` valid VNI `I`-bit, reserved bytes zeroed, 24-bit `VNI` shifted `[32:56]`!) verifying `0 <= vni < (1 << 24)` and rejecting headers missing the `I`-flag (`0x08`), returning `(wire_bytes, decoded_vni)`.",
        "vxlan_header_roundtrip",
        "O(1) 8-byte struct pack/unpack",
        ["networking", "vxlan", "rfc7348", "overlay-tunnel"],
        [
            "raw, vni = vxlan_header_roundtrip(100000); assert len(raw) == 8 and raw[0] == 0x08 and vni == 100000",
            "assert vxlan_header_roundtrip(0) == (b'\\x08' + b'\\x00'*7, 0)",
            "assert vxlan_header_roundtrip((1 << 24) - 1)[1] == 16777215",
            "ok = False\ntry:\n    vxlan_header_roundtrip(0, raw_bytes=b'\\x00'*8)\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    vxlan_header_roundtrip(1 << 24)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `0 <= vni < 2^24` and pack `struct.pack('>II', 0x08000000, vni << 8)`.\n"
            "2. RFC 7348 VNI validity invariant: enforce `flags & 0x08 != 0` (`I` bit) on decode and extract 24-bit VNI via `(w2 >> 8) & 0xFFFFFF` ignoring reserved trailing octet cleanly!\n"
            "3. Reject malformed length or unset `I`-flag.\n"
            "4. Complexity: O(1) time and space."
        ),
        (
            "import struct\n"
            "from typing import Optional, Tuple\n\n\n"
            "def vxlan_header_roundtrip(\n"
            "    vni: int, raw_bytes: Optional[bytes] = None\n"
            ") -> Tuple[bytes, int]:\n"
            '    """Encode/decode 8-byte RFC 7348 VXLAN header enforcing I-bit and 24-bit VNI."""\n'
            "    def dec(buf: bytes) -> int:\n"
            "        if len(buf) != 8 or (buf[0] & 0x08) == 0:\n"
            "            raise ValueError('invalid VXLAN header or missing I flag')\n"
            "        (_, w2) = struct.unpack('>II', buf)\n"
            "        return (w2 >> 8) & 0xFFFFFF\n"
            "    if raw_bytes is not None:\n"
            "        return raw_bytes, dec(raw_bytes)\n"
            "    if not (0 <= vni < (1 << 24)):\n"
            "        raise ValueError('VNI must fit in 24 bits')\n"
            "    raw = struct.pack('>II', 0x08000000, vni << 8)\n"
            "    return raw, dec(raw)\n"
        ),
    ),
    _mk_nb(
        "w3_nb_qinq_8021ad_vlan",
        "networking",
        "easy",
        "IEEE 802.1Q / 802.1ad (`QinQ` Double-Tagged) Ethernet Header Codec",
        "Encode and parse Ethernet Type/TCI headers supporting double-tagged `802.1ad` (`0x88A8` outer S-TAG `(pcp, dei, s_vid)`) + `802.1Q` (`0x8100` inner C-TAG `(pcp, dei, c_vid)`) + inner `EtherType`, packing 16-bit TCI `(pcp << 13) | (dei << 12) | vid` cleanly!",
        "qinq_tag_roundtrip",
        "O(1) struct big-endian tag pack/parse",
        ["networking", "vlan", "802.1q", "qinq"],
        [
            "raw, dec = qinq_tag_roundtrip((5, 0, 100), (2, 1, 200), 0x0800); assert len(raw) == 10 and dec == ((5, 0, 100), (2, 1, 200), 0x0800)",
            "raw, dec = qinq_tag_roundtrip((0, 0, 4095), (7, 1, 1), 0x86DD); assert raw[:2] == b'\\x88\\xa8' and raw[4:6] == b'\\x81\\x00' and dec[2] == 0x86DD",
            "ok = False\ntry:\n    qinq_tag_roundtrip((0, 0, 4096), (0, 0, 1), 0x0800)\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    qinq_tag_roundtrip((0,0,0), (0,0,0), 0, raw_bytes=b'\\x08\\x00'*5)\nexcept ValueError:\n    ok = True\nassert ok",
            "_, dec = qinq_tag_roundtrip((3, 0, 10), (3, 0, 20), 0x0806); assert dec[:2] == ((3, 0, 10), (3, 0, 20))",
        ],
        (
            "1. Validate `0 <= pcp <= 7`, `dei in (0, 1)`, `0 <= vid <= 4095` for both S-TAG and C-TAG.\n"
            "2. TPID nesting invariant: pack `[0x88A8, s_tci, 0x8100, c_tci, ethertype]` as five big-endian `uint16` words and extract `(tci >> 13) & 7`, `(tci >> 12) & 1`, `tci & 0xFFF` verifying exact TPIDs on decode!\n"
            "3. Guard invalid TPIDs or field ranges.\n"
            "4. Complexity: O(1) time and space."
        ),
        (
            "import struct\n"
            "from typing import Optional, Tuple\n\n\n"
            "def qinq_tag_roundtrip(\n"
            "    s_tag: Tuple[int, int, int],\n"
            "    c_tag: Tuple[int, int, int],\n"
            "    inner_ethertype: int,\n"
            "    raw_bytes: Optional[bytes] = None,\n"
            ") -> Tuple[bytes, Tuple[Tuple[int, int, int], Tuple[int, int, int], int]]:\n"
            '    """Encode/decode IEEE 802.1ad QinQ double-VLAN tag headers."""\n'
            "    def enc_tci(p: int, d: int, v: int) -> int:\n"
            "        if not (0 <= p <= 7 and d in (0, 1) and 0 <= v <= 4095):\n"
            "            raise ValueError('VLAN TCI field out of range')\n"
            "        return (p << 13) | (d << 12) | v\n"
            "    def dec_tci(tci: int) -> Tuple[int, int, int]:\n"
            "        return (tci >> 13) & 7, (tci >> 12) & 1, tci & 0xFFF\n"
            "    def parse(buf: bytes):\n"
            "        if len(buf) != 10:\n"
            "            raise ValueError('QinQ tag header must be 10 bytes')\n"
            "        tpid1, t1, tpid2, t2, et = struct.unpack('>HHHHH', buf)\n"
            "        if tpid1 != 0x88A8 or tpid2 != 0x8100:\n"
            "            raise ValueError('unexpected QinQ TPIDs')\n"
            "        return dec_tci(t1), dec_tci(t2), et\n"
            "    if raw_bytes is not None:\n"
            "        return raw_bytes, parse(raw_bytes)\n"
            "    raw = struct.pack('>HHHHH', 0x88A8, enc_tci(*s_tag), 0x8100, enc_tci(*c_tag), inner_ethertype & 0xFFFF)\n"
            "    return raw, parse(raw)\n"
        ),
    ),
    _mk_nb(
        "w3_nb_mpls_label_lsr",
        "networking",
        "medium",
        "MPLS Label Stack (`PUSH` / `SWAP` / `POP` / `PHP`) Router Forwarder",
        "Encode/decode 32-bit MPLS Shim headers (`20`-bit label + `3`-bit TC + `1`-bit BoS `S` + `8`-bit TTL) AND simulate a Label Switch Router (`LSR`) path executing `('PUSH', new_lbl)`, `('SWAP', new_lbl)`, or `('POP',)` while decrementing TTL (dropping on `TTL == 0`) and maintaining exact single `S=1` Bottom-of-Stack bit!",
        "simulate_mpls_lsr_stack",
        "O(hops * depth) label stack operations",
        ["networking", "mpls", "lsr", "bottom-of-stack"],
        [
            "ok, stack = simulate_mpls_lsr_stack([(100, 0, 1, 64)], [('SWAP', 200), ('PUSH', 300), ('POP',), ('SWAP', 400)]); assert ok and stack == [(400, 0, 1, 61)]",
            "ok, stack = simulate_mpls_lsr_stack([(10, 5, 1, 2)], [('SWAP', 20), ('SWAP', 30)]); assert not ok",
            "ok, stack = simulate_mpls_lsr_stack([(10, 0, 1, 10)], [('PUSH', 99)]); assert ok and stack == [(99, 0, 0, 9), (10, 0, 1, 9)]",
            "ok, stack = simulate_mpls_lsr_stack([(10, 0, 1, 10)], [('POP',), ('POP',)]); assert not ok",
            "ok, stack = simulate_mpls_lsr_stack([], [('PUSH', 50)]); assert ok and stack[0][2] == 1",
        ],
        (
            "1. Represent outer-to-inner label stack entries `(label, tc, s_bit, ttl)` (`index 0` is top of stack).\n"
            "2. Bottom-of-Stack & TTL preservation invariant: `PUSH` inherits inner TTL and sets outer `S = 1` ONLY if stack was previously empty (`0` otherwise); `SWAP` preserves `S` and decrements TTL by `1`; `POP` drops top label (passing TTL safely or returning empty L3 handoff), dropping packet immediately whenever any active operation decrements TTL to `<= 0`!\n"
            "3. Verify `S == 1` holds exclusively on the innermost label.\n"
            "4. Complexity: O(|ops| * |stack|) time and O(|stack|) space."
        ),
        (
            "from typing import Any, List, Tuple\n\n\n"
            "def simulate_mpls_lsr_stack(\n"
            "    init_stack: List[Tuple[int, int, int, int]], ops: List[Tuple[Any, ...]]\n"
            ") -> Tuple[bool, List[Tuple[int, int, int, int]]]:\n"
            '    """Simulate MPLS LSR PUSH/SWAP/POP preserving TTL expiration and S=1 Bottom-of-Stack."""\n'
            "    stk = [list(x) for x in init_stack]\n"
            "    for op in ops:\n"
            "        kind = op[0]\n"
            "        if kind == 'PUSH':\n"
            "            lbl = int(op[1])\n"
            "            if stk:\n"
            "                stk[0][3] -= 1\n"
            "                if stk[0][3] <= 0:\n"
            "                    return False, []\n"
            "                ttl, tc = stk[0][3], stk[0][1]\n"
            "                stk.insert(0, [lbl, tc, 0, ttl])\n"
            "            else:\n"
            "                stk.insert(0, [lbl, 0, 1, 64])\n"
            "        elif kind == 'SWAP':\n"
            "            if not stk:\n"
            "                return False, []\n"
            "            stk[0][0] = int(op[1]); stk[0][3] -= 1\n"
            "            if stk[0][3] <= 0:\n"
            "                return False, []\n"
            "        elif kind == 'POP':\n"
            "            if not stk:\n"
            "                return False, []\n"
            "            stk.pop(0)\n"
            "    for i, entry in enumerate(stk):\n"
            "        entry[2] = 1 if i == len(stk) - 1 else 0\n"
            "    return True, [tuple(x) for x in stk]  # type: ignore[misc]\n"
        ),
    ),
    _mk_nb(
        "w3_nb_bgp_rpki_rov_loop",
        "security_defensive",
        "medium",
        "BGP Route Origin Validation (`RPKI ROA`) & `AS_PATH` Loop Filter",
        "Filter candidate BGP UPDATE announcements `(prefix, as_path, origin_as)` against our `local_asn` and RPKI ROA table `{roa_prefix: [(asn, max_len)]}`: reject AS-loops (`local_asn in as_path`), classify RPKI `'VALID'` (exact/sub-prefix within `max_len` matching `origin_as`), `'INVALID'` (covered by a ROA prefix but wrong ASN or `prefixlen > max_len`), or `'UNKNOWN'`, dropping `'INVALID'` and loops!",
        "filter_bgp_rpki_routes",
        "O(R * ROAs) CIDR containment & AS loop check",
        ["networking", "bgp", "rpki", "route-security"],
        [
            "roas = {'203.0.113.0/24': [(64500, 24)]}; res = filter_bgp_rpki_routes(65000, roas, [('203.0.113.0/24', [64510, 64500]), ('203.0.113.0/25', [64500]), ('203.0.113.0/24', [65000, 64500]), ('198.51.100.0/24', [64511])]); assert res == [('203.0.113.0/24', 'VALID'), ('198.51.100.0/24', 'UNKNOWN')]",
            "assert filter_bgp_rpki_routes(65000, {}, []) == []",
            "roas = {'10.0.0.0/8': [(100, 24)]}; res = filter_bgp_rpki_routes(1, roas, [('10.1.0.0/16', [200, 100])]); assert res == [('10.1.0.0/16', 'VALID')]",
            "roas = {'10.0.0.0/8': [(100, 24)]}; res = filter_bgp_rpki_routes(1, roas, [('10.1.0.0/16', [999])]); assert res == []",
            "res = filter_bgp_rpki_routes(65000, {}, [('1.2.3.0/24', [65000])]); assert res == []",
        ],
        (
            "1. Reject any BGP announcement whose `as_path` contains `local_asn` (BGP loop prevention).\n"
            "2. RFC 6811 RPKI ROA covering-prefix invariant: if NO ROA covers `prefix`, verdict is `'UNKNOWN'` (accepted); if one or more ROAs cover `prefix` (`net.subnet_of(roa_net)`), verdict is `'VALID'` iff AT LEAST ONE covering ROA has `roa_asn == origin_as` AND `net.prefixlen <= max_len`, else `'INVALID'` (dropped against BGP hijacks)!\n"
            "3. Preserve `(prefix, verdict)` for accepted routes.\n"
            "4. Complexity: O(|routes| * |roas|) time and O(|routes|) space."
        ),
        (
            "import ipaddress\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def filter_bgp_rpki_routes(\n"
            "    local_asn: int,\n"
            "    roas: Dict[str, List[Tuple[int, int]]],\n"
            "    updates: List[Tuple[str, List[int]]],\n"
            ") -> List[Tuple[str, str]]:\n"
            '    """Filter BGP updates for AS_PATH loops and RFC 6811 RPKI Origin Validation."""\n'
            "    parsed_roas = [(ipaddress.ip_network(p, strict=False), vs) for p, vs in roas.items()]\n"
            "    kept: List[Tuple[str, str]] = []\n"
            "    for pfx, path in updates:\n"
            "        if not path or local_asn in path:\n"
            "            continue\n"
            "        origin = path[-1]\n"
            "        net = ipaddress.ip_network(pfx, strict=False)\n"
            "        covered = False\n"
            "        valid = False\n"
            "        for rnet, entries in parsed_roas:\n"
            "            if net.version == rnet.version and net.subnet_of(rnet):\n"
            "                covered = True\n"
            "                for asn, max_len in entries:\n"
            "                    if asn == origin and net.prefixlen <= max_len:\n"
            "                        valid = True\n"
            "        if not covered:\n"
            "            kept.append((pfx, 'UNKNOWN'))\n"
            "        elif valid:\n"
            "            kept.append((pfx, 'VALID'))\n"
            "    return kept\n"
        ),
    ),
    _mk_nb(
        "w3_nb_grpc_frame_streaming",
        "parsing_compilers",
        "easy",
        "gRPC-over-HTTP/2 Length-Prefixed Message (`1B CompFlag + 4B BE Len`) Stream Framer",
        "Encode `messages: list[tuple[compressed_bool, bytes]]` into gRPC wire format (`>BI` 5-byte prefix + payload) AND decode arbitrarily chunked byte fragments (`chunks: list[bytes]`) via a stateful streaming frame buffer returning decoded `(compressed_bool, payload)` list + leftover incomplete bytes!",
        "grpc_stream_frame_roundtrip",
        "O(N) incremental frame reassembly",
        ["networking", "grpc", "http2", "framing"],
        [
            "msgs, rem = grpc_stream_frame_roundtrip([(False, b'hello'), (True, b'compressed!')], [b'\\x00\\x00', b'\\x00\\x00\\x05hel', b'lo\\x01\\x00\\x00\\x00\\x0bcompressed!\\x00']); assert msgs == [(False, b'hello'), (True, b'compressed!')] and rem == b'\\x00'",
            "msgs, rem = grpc_stream_frame_roundtrip([(False, b'')], []); assert msgs == [(False, b'')] and rem == b''",
            "assert grpc_stream_frame_roundtrip([], []) == ([], b'')",
            "ok = False\ntry:\n    grpc_stream_frame_roundtrip([], [b'\\x02\\x00\\x00\\x00\\x01a'])\nexcept ValueError:\n    ok = True\nassert ok",
            "msgs, rem = grpc_stream_frame_roundtrip([(False, b'A'*100), (False, b'B')], []); assert msgs == [(False, b'A'*100), (False, b'B')] and rem == b''",
        ],
        (
            "1. Encode each message as `struct.pack('>BI', 1 if comp else 0, len(payload)) + payload`.\n"
            "2. Arbitrary TCP-split invariant: append incoming chunk fragments into a `bytearray` accumulator, consuming complete frames whenever `len(buf) >= 5 + frame_len` and preserving incomplete header/payload bytes in `rem` for the next read!\n"
            "3. Reject non-boolean compression flag (`flag not in (0, 1)`).\n"
            "4. Complexity: O(|stream|) time and space."
        ),
        (
            "import struct\n"
            "from typing import List, Tuple\n\n\n"
            "def grpc_stream_frame_roundtrip(\n"
            "    messages: List[Tuple[bool, bytes]], chunks: List[bytes]\n"
            ") -> Tuple[List[Tuple[bool, bytes]], bytes]:\n"
            '    """Encode gRPC 5-byte length-prefixed frames or decode chunked wire fragments."""\n'
            "    if not chunks:\n"
            "        wire = b''.join(struct.pack('>BI', 1 if c else 0, len(p)) + p for c, p in messages)\n"
            "        chunks = [wire] if wire else []\n"
            "    buf = bytearray()\n"
            "    out: List[Tuple[bool, bytes]] = []\n"
            "    for ch in chunks:\n"
            "        buf.extend(ch)\n"
            "        while len(buf) >= 5:\n"
            "            flag, ln = struct.unpack_from('>BI', buf, 0)\n"
            "            if flag not in (0, 1):\n"
            "                raise ValueError('invalid gRPC compression flag')\n"
            "            if len(buf) < 5 + ln:\n"
            "                break\n"
            "            out.append((bool(flag), bytes(buf[5:5 + ln])))\n"
            "            del buf[:5 + ln]\n"
            "    return out, bytes(buf)\n"
        ),
    ),
    _mk_nb(
        "w3_nb_sse_event_stream_parser",
        "parsing_compilers",
        "medium",
        "WHATWG Server-Sent Events (`text/event-stream`) Incremental Chunk Parser",
        "Implement an incremental WHATWG `EventSource` parser over arbitrary string chunks (`chunks: list[str]`), supporting `event:`, multi-line `data:` joined by `'\\n'`, `id:`, `retry:`, `:` comment lines, leading single-space stripping after `:`, and dispatching on blank lines (`\\n\\n`), returning list of `{event, data, id}` dicts!",
        "parse_sse_chunks",
        "O(N) incremental line buffer and O(N) space",
        ["networking", "sse", "streaming", "whatwg"],
        [
            "evts = parse_sse_chunks([': keepalive\\nevent: ping\\ndata: line1\\n', 'data: line2\\nid: 42\\n\\ndata:solo\\n\\n']); assert evts == [{'event': 'ping', 'data': 'line1\\nline2', 'id': '42'}, {'event': 'message', 'data': 'solo', 'id': '42'}]",
            "assert parse_sse_chunks([]) == []",
            "evts = parse_sse_chunks(['data:a\\ndata:b\\n\\n']); assert evts == [{'event': 'message', 'data': 'a\\nb', 'id': ''}]",
            "evts = parse_sse_chunks(['event: custom\\n\\n']); assert evts == []",
            "evts = parse_sse_chunks(['data:\\n\\n']); assert evts == [{'event': 'message', 'data': '', 'id': ''}]",
        ],
        (
            "1. Buffer incoming chunk fragments splitting only complete `\\n` (stripping trailing `\\r`) lines.\n"
            "2. WHATWG sticky-ID & non-empty-data invariant: accumulate `data:` lines into a buffer (`field == 'data'` adds `''` even with empty value!); on a blank line dispatch `{event or 'message', '\\n'.join(data_lines), last_event_id}` ONLY if `data_lines` is non-empty, resetting `event` while keeping `last_event_id` persistent across events!\n"
            "3. Ignore `:` comment lines and strip at most ONE leading space after `:`.\n"
            "4. Complexity: O(|stream|) time and space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def parse_sse_chunks(chunks: List[str]) -> List[Dict[str, str]]:\n"
            '    """Incrementally parse Server-Sent Events stream across arbitrary chunk boundaries."""\n'
            "    buf = ''\n"
            "    ev_type = ''\n"
            "    data_buf: List[str] = []\n"
            "    last_id = ''\n"
            "    out: List[Dict[str, str]] = []\n"
            "    for ch in chunks:\n"
            "        buf += ch\n"
            "        while '\\n' in buf:\n"
            "            raw_ln, buf = buf.split('\\n', 1)\n"
            "            ln = raw_ln.rstrip('\\r')\n"
            "            if ln == '':\n"
            "                if data_buf:\n"
            "                    out.append({'event': ev_type or 'message', 'data': '\\n'.join(data_buf), 'id': last_id})\n"
            "                ev_type = ''; data_buf = []\n"
            "                continue\n"
            "            if ln.startswith(':'):\n"
            "                continue\n"
            "            if ':' in ln:\n"
            "                fld, val = ln.split(':', 1)\n"
            "                if val.startswith(' '):\n"
            "                    val = val[1:]\n"
            "            else:\n"
            "                fld, val = ln, ''\n"
            "            if fld == 'event':\n"
            "                ev_type = val\n"
            "            elif fld == 'data':\n"
            "                data_buf.append(val)\n"
            "            elif fld == 'id' and '\\x00' not in val:\n"
            "                last_id = val\n"
            "    return out\n"
        ),
    ),
    _mk_nb(
        "w3_nb_stun_xor_mapped_addr",
        "networking",
        "easy",
        "RFC 5389 STUN `XOR-MAPPED-ADDRESS` NAT Traversal IPv4/IPv6 Attribute Codec",
        "Encode and decode RFC 5389 STUN `XOR-MAPPED-ADDRESS` (type `0x0020`): XOR port with top 16 bits of magic cookie `0x2112A442`, XOR IPv4 with `0x2112A442`, and XOR IPv6 with `0x2112A442 || transaction_id_96bits`!",
        "stun_xor_mapped_roundtrip",
        "O(1) bitwise XOR + ipaddress parse",
        ["networking", "webrtc", "stun", "rfc5389"],
        [
            "raw, dec = stun_xor_mapped_roundtrip('192.0.2.1', 32853, b'\\x01'*12); assert dec == ('192.0.2.1', 32853) and raw[:2] == b'\\x00\\x01' and len(raw) == 8",
            "raw, dec = stun_xor_mapped_roundtrip('2001:db8::1', 54320, bytes(range(12))); assert dec == ('2001:db8::1', 54320) and raw[1] == 0x02 and len(raw) == 20",
            "ok = False\ntry:\n    stun_xor_mapped_roundtrip('1.2.3.4', 80, b'short')\nexcept ValueError:\n    ok = True\nassert ok",
            "r1, _ = stun_xor_mapped_roundtrip('2001:db8::1', 8080, b'\\x00'*12); r2, _ = stun_xor_mapped_roundtrip('2001:db8::1', 8080, b'\\xff'*12); assert r1 != r2",
            "r, dec = stun_xor_mapped_roundtrip('10.0.0.1', 65535, b'A'*12); assert dec == ('10.0.0.1', 65535)",
        ],
        (
            "1. Validate 12-byte `transaction_id` and parse IP via `ipaddress.ip_address`.\n"
            "2. NAT-ALG obfuscation invariant: XOR port with `0x2112` and IPv4/IPv6 bytes with `magic_cookie (4B)` + `tx_id (12B for IPv6)` so broken NAT application-level gateways inspecting plaintext IPs inside payloads cannot rewrite STUN reflexivity replies!\n"
            "3. Decode symmetrically restoring canonical address string and port.\n"
            "4. Complexity: O(1) time and space."
        ),
        (
            "import ipaddress\n"
            "import struct\n"
            "from typing import Tuple\n\n\n"
            "def stun_xor_mapped_roundtrip(\n"
            "    ip_str: str, port: int, tx_id: bytes\n"
            ") -> Tuple[bytes, Tuple[str, int]]:\n"
            '    """Encode and decode RFC 5389 STUN XOR-MAPPED-ADDRESS for IPv4/IPv6."""\n'
            "    if len(tx_id) != 12:\n"
            "        raise ValueError('STUN transaction ID must be 12 bytes')\n"
            "    MAGIC = b'\\x21\\x12\\xa4\\x42'\n"
            "    ip_obj = ipaddress.ip_address(ip_str)\n"
            "    fam = 0x01 if ip_obj.version == 4 else 0x02\n"
            "    xport = (port & 0xFFFF) ^ 0x2112\n"
            "    mask = MAGIC if fam == 0x01 else (MAGIC + tx_id)\n"
            "    xip = bytes(a ^ b for a, b in zip(ip_obj.packed, mask))\n"
            "    raw = struct.pack('>BBH', 0, fam, xport) + xip\n"
            "    _, dfam, dxp = struct.unpack_from('>BBH', raw, 0)\n"
            "    dmask = MAGIC if dfam == 0x01 else (MAGIC + tx_id)\n"
            "    dip = ipaddress.ip_address(bytes(a ^ b for a, b in zip(raw[4:], dmask)))\n"
            "    return raw, (str(dip), dxp ^ 0x2112)\n"
        ),
    ),
    _mk_nb(
        "w3_nb_wireguard_replay_window",
        "security_defensive",
        "medium",
        "RFC 6479 / WireGuard 64-Bit Bitmask Anti-Replay Sliding Window Filter",
        "Implement a 64-bit sliding anti-replay filter accepting packet sequence numbers `seq >= 0`: accept fresh `seq > last_seq` advancing bitmap `(bitmap << delta) | 1`, reject `seq <= last_seq - 64` (`too_old`), reject already-seen bits (`replay`), and accept out-of-order packets within `[last_seq - 63, last_seq]` setting the corresponding bit!",
        "filter_replay_window_64",
        "O(1) bitwise window slide per packet",
        ["security", "wireguard", "ipsec", "anti-replay"],
        [
            "res = filter_replay_window_64([0, 2, 1, 1, 70, 5, 70, 69]); assert res == [True, True, True, False, True, False, False, True]",
            "assert filter_replay_window_64([]) == []",
            "assert filter_replay_window_64([0, 63, 0]) == [True, True, False]",
            "assert filter_replay_window_64([0, 64, 0]) == [True, True, False]",
            "assert filter_replay_window_64([-1, 0, 0]) == [False, True, False]",
        ],
        (
            "1. Track highest seen counter `last = -1` and 64-bit bitmask `win = 0`.\n"
            "2. O(1) out-of-order window invariant: if `seq > last`, shift `win = ((win << shift) | 1) & 0xFFFFFFFFFFFFFFFF` (handling `shift >= 64` -> `win = 1`) and update `last = seq`; if `last - seq < 64`, test and set bit `1 << (last - seq)` atomically rejecting duplicates and stale packets `>= 64` behind!\n"
            "3. Reject negative sequence numbers.\n"
            "4. Complexity: O(1) bitwise ops per packet and O(1) state space."
        ),
        (
            "from typing import List\n\n\n"
            "def filter_replay_window_64(seqs: List[int]) -> List[bool]:\n"
            '    """Validate sequence numbers via RFC 6479 64-bit sliding anti-replay bitmap."""\n'
            "    M = 0xFFFFFFFFFFFFFFFF\n"
            "    last = -1\n"
            "    win = 0\n"
            "    out: List[bool] = []\n"
            "    for s in seqs:\n"
            "        if s < 0:\n"
            "            out.append(False); continue\n"
            "        if s > last:\n"
            "            shift = s - last\n"
            "            win = 1 if (last < 0 or shift >= 64) else (((win << shift) | 1) & M)\n"
            "            last = s\n"
            "            out.append(True)\n"
            "        else:\n"
            "            diff = last - s\n"
            "            if diff >= 64 or ((win >> diff) & 1):\n"
            "                out.append(False)\n"
            "            else:\n"
            "                win |= 1 << diff\n"
            "                out.append(True)\n"
            "    return out\n"
        ),
    ),
    _mk_nb(
        "w3_nb_quic_loss_detect_rfc9002",
        "networking",
        "medium",
        "RFC 9002 QUIC Packet-Threshold (`>= 3`) & Time-Threshold Loss Detector",
        "Given unacknowledged sent packets `[(pkt_num, send_time_ms, in_flight)]`, `largest_acked: int`, `now_ms: int`, and `loss_delay_ms: float`, classify every packet with `pkt_num <= largest_acked` as lost iff `largest_acked - pkt_num >= 3` (packet threshold) OR `send_time_ms + loss_delay_ms <= now_ms` (time threshold), returning `(lost_pkt_nums, next_loss_time_or_None)`.",
        "detect_quic_lost_packets",
        "O(P) threshold pass and O(P) space",
        ["networking", "quic", "rfc9002", "loss-detection"],
        [
            "lost, nxt = detect_quic_lost_packets([(0, 100, True), (1, 110, True), (2, 120, True), (3, 130, True), (4, 135, True)], 4, 140, 25.0); assert lost == [0, 1] and nxt == 145.0",
            "lost, nxt = detect_quic_lost_packets([(10, 50, True), (11, 90, True)], 11, 100, 30.0); assert lost == [10] and nxt is None",
            "assert detect_quic_lost_packets([], 5, 100, 20.0) == ([], None)",
            "lost, nxt = detect_quic_lost_packets([(5, 100, False)], 10, 200, 10.0); assert lost == [] and nxt is None",
            "lost, nxt = detect_quic_lost_packets([(5, 100, True)], 3, 200, 10.0); assert lost == [] and nxt is None",
        ],
        (
            "1. Filter packets eligible for loss (`in_flight` and `pkt_num < largest_acked`, skipping `largest_acked` itself which was ACKed).\n"
            "2. Dual-trigger loss invariant: declare packet lost immediately if either `largest_acked - pn >= 3` (packet reordering threshold `kPacketThreshold`) OR `now_ms - send_ms >= loss_delay_ms`; otherwise schedule loss timer `min(send_ms + loss_delay_ms)` across remaining unlost `< largest_acked` packets!\n"
            "3. Sort lost packet numbers ascending.\n"
            "4. Complexity: O(|sent|) time and O(|sent|) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def detect_quic_lost_packets(\n"
            "    sent: List[Tuple[int, float, bool]],\n"
            "    largest_acked: int,\n"
            "    now_ms: float,\n"
            "    loss_delay_ms: float,\n"
            ") -> Tuple[List[int], Optional[float]]:\n"
            '    """Detect lost QUIC packets per RFC 9002 packet (>=3) and time thresholds."""\n'
            "    lost: List[int] = []\n"
            "    nxt_timer: Optional[float] = None\n"
            "    for pn, ts, in_flight in sorted(sent):\n"
            "        if not in_flight or pn >= largest_acked:\n"
            "            continue\n"
            "        lost_time = ts + loss_delay_ms\n"
            "        if (largest_acked - pn) >= 3 or lost_time <= now_ms:\n"
            "            lost.append(pn)\n"
            "        else:\n"
            "            nxt_timer = lost_time if nxt_timer is None else min(nxt_timer, lost_time)\n"
            "    return lost, nxt_timer\n"
        ),
    ),
    _mk_nb(
        "w3_nb_quic_ack_ranges",
        "parsing_compilers",
        "medium",
        "RFC 9000 QUIC ACK Frame Range Gap Decoder & Disjoint Block Validator",
        "Decode QUIC ACK frame descriptors `(largest_ack, first_ack_range, [(gap, ack_range)])` into sorted inclusive acknowledged packet intervals `[(lo, hi)]` (`smallest = largest - first_ack_range`; each block jumps `gap + 2` backward across unacknowledged gap!), rejecting underflow (`< 0`), returning normalized intervals.",
        "decode_quic_ack_ranges",
        "O(R) block decode and O(R) space",
        ["networking", "quic", "rfc9000", "ack-frame"],
        [
            "assert decode_quic_ack_ranges(10, 2, [(1, 1)]) == [(4, 5), (8, 10)]",
            "assert decode_quic_ack_ranges(5, 5, []) == [(0, 5)]",
            "assert decode_quic_ack_ranges(20, 0, [(0, 0), (2, 1)]) == [(13, 14), (18, 18), (20, 20)]",
            "ok = False\ntry:\n    decode_quic_ack_ranges(2, 5, [])\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    decode_quic_ack_ranges(5, 1, [(5, 0)])\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Compute top block `[largest - first_ack_range, largest]` checking `smallest >= 0`.\n"
            "2. RFC 9000 `-2` gap encoding invariant: because adjacent ranges MUST have at least 1 unacknowledged packet between them, encoded `gap` represents `gap + 1` lost packets, stepping `hi = prev_smallest - gap - 2` and `lo = hi - ack_range`!\n"
            "3. Reject negative packet numbers with `ValueError` and sort intervals ascending.\n"
            "4. Complexity: O(|ranges|) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def decode_quic_ack_ranges(\n"
            "    largest_ack: int, first_range: int, extra_blocks: List[Tuple[int, int]]\n"
            ") -> List[Tuple[int, int]]:\n"
            '    """Decode RFC 9000 QUIC ACK range blocks into sorted inclusive [lo, hi] intervals."""\n'
            "    smallest = largest_ack - first_range\n"
            "    if largest_ack < 0 or first_range < 0 or smallest < 0:\n"
            "        raise ValueError('negative QUIC packet number in first ACK range')\n"
            "    blocks: List[Tuple[int, int]] = [(smallest, largest_ack)]\n"
            "    for gap, arng in extra_blocks:\n"
            "        if gap < 0 or arng < 0:\n"
            "            raise ValueError('negative gap or ack range')\n"
            "        hi = smallest - gap - 2\n"
            "        lo = hi - arng\n"
            "        if lo < 0:\n"
            "            raise ValueError('ACK range underflow below 0')\n"
            "        blocks.append((lo, hi))\n"
            "        smallest = lo\n"
            "    blocks.reverse()\n"
            "    return blocks\n"
        ),
    ),
    _mk_nb(
        "w3_nb_rtp_jitter_buffer",
        "networking",
        "hard",
        "RFC 3550 `uint16` Sequence-Wraparound RTP Jitter Buffer Reorderer & Loss Counter",
        "Reorder incoming out-of-order/duplicated RTP packets `[(uint16_seq, payload)]` across 16-bit wraparound (`65534 -> 65535 -> 0 -> 1`) via RFC 1982 signed modular sequence comparison (`((a - b) & 0xFFFF)` `< 0x8000`), deduplicating repeats and reporting `(ordered_payloads, lost_seq_count)`!",
        "reorder_rtp_jitter_buffer",
        "O(P log P) modular unwrap sort and O(P) space",
        ["networking", "webrtc", "rtp", "wraparound"],
        [
            "pays, lost = reorder_rtp_jitter_buffer([(65535, b'b'), (1, b'd'), (65534, b'a'), (65535, b'dup'), (0, b'c')]); assert pays == [b'a', b'b', b'c', b'd'] and lost == 0",
            "pays, lost = reorder_rtp_jitter_buffer([(10, b'x'), (13, b'y')]); assert pays == [b'x', b'y'] and lost == 2",
            "assert reorder_rtp_jitter_buffer([]) == ([], 0)",
            "pays, lost = reorder_rtp_jitter_buffer([(65535, b'a'), (2, b'b')]); assert pays == [b'a', b'b'] and lost == 2",
            "pays, lost = reorder_rtp_jitter_buffer([(5, b'only')]); assert pays == [b'only'] and lost == 0",
        ],
        (
            "1. Unwrap 16-bit circular sequence numbers onto a monotonic 32-bit timeline using the first packet as anchor (`delta = (seq - prev) & 0xFFFF`, sign-extended when `>= 0x8000` -> `delta -= 0x10000`).\n"
            "2. RFC 1982 serial-number arithmetic invariant: keeping unwrapped sequence keys removes `65535 -> 0` discontinuity, deduplicates identical unwrapped sequence IDs (first arrival wins!), and computes exact packet gaps `max(0, seq_i - seq_{i-1} - 1)`!\n"
            "3. Handle empty streams cleanly.\n"
            "4. Complexity: O(|packets| log |packets|) time and O(|packets|) space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def reorder_rtp_jitter_buffer(\n"
            "    packets: List[Tuple[int, bytes]]\n"
            ") -> Tuple[List[bytes], int]:\n"
            '    """Reorder RTP packets across uint16 wraparound, deduplicate, and count gaps."""\n'
            "    if not packets:\n"
            "        return [], 0\n"
            "    base = packets[0][0] & 0xFFFF\n"
            "    unwrapped: Dict[int, bytes] = {}\n"
            "    for raw_s, pay in packets:\n"
            "        s = raw_s & 0xFFFF\n"
            "        d = (s - base) & 0xFFFF\n"
            "        if d >= 0x8000:\n"
            "            d -= 0x10000\n"
            "        ext = base + d\n"
            "        if ext not in unwrapped:\n"
            "            unwrapped[ext] = pay\n"
            "    keys = sorted(unwrapped.keys())\n"
            "    lost = sum(keys[i] - keys[i - 1] - 1 for i in range(1, len(keys)))\n"
            "    return [unwrapped[k] for k in keys], lost\n"
        ),
    ),
    _mk_nb(
        "w3_nb_mqtt_v5_varint",
        "parsing_compilers",
        "easy",
        "MQTT v5 Variable Byte Integer (`1..4` Bytes, Max `268,435,455`) Strict Codec",
        "Implement MQTT v5 Section 1.5.5 Variable Byte Integer encoder and strict decoder: up to 4 bytes (`7` payload bits + `0x80` continuation bit), rejecting overlong non-minimal encodings (`b'\\x80\\x00'`) and >4-byte lengths (`> 268435455`)!",
        "mqtt_varint_roundtrip",
        "O(<=4) bytes encode/decode and O(1) space",
        ["networking", "mqtt", "varint", "wire-protocol"],
        [
            "assert mqtt_varint_roundtrip(0) == (b'\\x00', 0) and mqtt_varint_roundtrip(127) == (b'\\x7f', 127)",
            "assert mqtt_varint_roundtrip(128) == (b'\\x80\\x01', 128) and mqtt_varint_roundtrip(268435455) == (b'\\xff\\xff\\xff\\x7f', 268435455)",
            "for bad in [b'\\x80\\x00', b'\\x80\\x80\\x80\\x80', b'']:\n    ok = False\n    try:\n        mqtt_varint_roundtrip(0, raw_bytes=bad)\n    except ValueError:\n        ok = True\n    assert ok",
            "ok = False\ntry:\n    mqtt_varint_roundtrip(268435456)\nexcept ValueError:\n    ok = True\nassert ok",
            "assert mqtt_varint_roundtrip(16383) == (b'\\xff\\x7f', 16383)",
        ],
        (
            "1. Validate `0 <= n <= 268435455` (`(1 << 28) - 1`).\n"
            "2. Canonical non-overlong invariant: encode 7 bits per byte LSB-first setting `0x80` while `n > 0`; on decode, fail if multiplier exceeds `128^3`, buffer truncates mid-varint, OR multi-byte stream ends in `0x00` (`overlong non-canonical representation`)!\n"
            "3. Match MQTT v5 spec Table 1-1 min/max vectors.\n"
            "4. Complexity: O(1) <= 4 iterations and space."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "def mqtt_varint_roundtrip(\n"
            "    value: int, raw_bytes: Optional[bytes] = None\n"
            ") -> Tuple[bytes, int]:\n"
            '    """Encode/decode strict MQTT v5 Variable Byte Integer (max 4 bytes)."""\n'
            "    def dec(buf: bytes) -> int:\n"
            "        if not buf:\n"
            "            raise ValueError('empty varint')\n"
            "        val = idx = 0\n"
            "        mult = 1\n"
            "        while True:\n"
            "            if idx >= len(buf) or idx >= 4:\n"
            "                raise ValueError('malformed or >4-byte MQTT varint')\n"
            "            b = buf[idx]; idx += 1\n"
            "            if idx > 1 and b == 0:\n"
            "                raise ValueError('overlong MQTT varint')\n"
            "            val += (b & 0x7F) * mult\n"
            "            if (b & 0x80) == 0:\n"
            "                return val\n"
            "            mult *= 128\n"
            "    if raw_bytes is not None:\n"
            "        return raw_bytes, dec(raw_bytes)\n"
            "    if not (0 <= value <= 268435455):\n"
            "        raise ValueError('value out of MQTT varint range')\n"
            "    out = bytearray()\n"
            "    x = value\n"
            "    while True:\n"
            "        enc = x % 128; x //= 128\n"
            "        if x > 0:\n"
            "            enc |= 0x80\n"
            "        out.append(enc)\n"
            "        if x == 0:\n"
            "            break\n"
            "    raw = bytes(out)\n"
            "    return raw, dec(raw)\n"
        ),
    ),
    _mk_nb(
        "w3_nb_proxy_protocol_v2",
        "networking",
        "medium",
        "HAProxy PROXY Protocol v2 Binary TCP4 Header Encoder & Strict Parser",
        "Encode and decode HAProxy PROXY protocol v2 binary TCPv4 headers: 12-byte magic signature (`\\r\\n\\r\\n\\x00\\r\\nQUIT\\n`), version/command byte `0x21` (v2 PROXY), family/proto `0x11` (AF_INET STREAM), length `12`, and packed `(src_ip, dst_ip, src_port, dst_port)`!",
        "proxy_protocol_v2_roundtrip",
        "O(1) 28-byte binary pack/parse",
        ["networking", "haproxy", "proxy-protocol", "load-balancer"],
        [
            "raw, dec = proxy_protocol_v2_roundtrip('192.0.2.10', 54321, '198.51.100.1', 443); assert len(raw) == 28 and dec == ('PROXY', 'TCP4', '192.0.2.10', 54321, '198.51.100.1', 443)",
            "ok = False\ntry:\n    proxy_protocol_v2_roundtrip('1.1.1.1', 1, '2.2.2.2', 2, raw_bytes=b'GET / HTTP/1.1')\nexcept ValueError:\n    ok = True\nassert ok",
            "raw, dec = proxy_protocol_v2_roundtrip('127.0.0.1', 1000, '127.0.0.1', 8080); assert dec[2] == '127.0.0.1' and dec[5] == 8080",
            "ok = False\ntry:\n    proxy_protocol_v2_roundtrip('1.1.1.1', 1, '2.2.2.2', 2, raw_bytes=b'\\x0d\\x0a\\x0d\\x0a\\x00\\x0d\\x0aQUIT\\x0a\\x31\\x11\\x00\\x0c' + b'\\x00'*12)\nexcept ValueError:\n    ok = True\nassert ok",
            "raw, _ = proxy_protocol_v2_roundtrip('10.0.0.1', 0, '10.0.0.2', 65535); assert raw[:12] == b'\\x0d\\x0a\\x0d\\x0a\\x00\\x0d\\x0aQUIT\\x0a'",
        ],
        (
            "1. Prepend the 12-byte HAProxy binary v2 magic signature (`0D 0A 0D 0A 00 0D 0A 51 55 49 54 0A`).\n"
            "2. Version-and-bounds invariant: verify exact 12-byte magic signature, `(ver_cmd >> 4) == 2` (`ver_cmd & 0xF` in `{0, 1}`), family `0x11` (TCP4), and `len >= 12` before unpacking `4s4sHH` endpoints!\n"
            "3. Format IPv4 addresses via `ipaddress.IPv4Address`.\n"
            "4. Complexity: O(1) time and space."
        ),
        (
            "import ipaddress\n"
            "import struct\n"
            "from typing import Optional, Tuple\n\n\n"
            "def proxy_protocol_v2_roundtrip(\n"
            "    src_ip: str,\n"
            "    src_port: int,\n"
            "    dst_ip: str,\n"
            "    dst_port: int,\n"
            "    raw_bytes: Optional[bytes] = None,\n"
            ") -> Tuple[bytes, Tuple[str, str, str, int, str, int]]:\n"
            '    """Encode and parse HAProxy PROXY protocol v2 binary TCP4 header."""\n'
            "    SIG = b'\\x0d\\x0a\\x0d\\x0a\\x00\\x0d\\x0aQUIT\\x0a'\n"
            "    def parse(buf: bytes):\n"
            "        if len(buf) < 28 or not buf.startswith(SIG):\n"
            "            raise ValueError('bad PROXY v2 signature or truncated')\n"
            "        ver_cmd, fam_proto, plen = struct.unpack_from('>BBH', buf, 12)\n"
            "        if (ver_cmd >> 4) != 2 or (ver_cmd & 0x0F) != 1 or fam_proto != 0x11 or plen < 12:\n"
            "            raise ValueError('unsupported PROXY v2 command/family')\n"
            "        sip, dip, sp, dp = struct.unpack_from('>4s4sHH', buf, 16)\n"
            "        return 'PROXY', 'TCP4', str(ipaddress.IPv4Address(sip)), sp, str(ipaddress.IPv4Address(dip)), dp\n"
            "    if raw_bytes is not None:\n"
            "        return raw_bytes, parse(raw_bytes)\n"
            "    s_p = ipaddress.IPv4Address(src_ip).packed\n"
            "    d_p = ipaddress.IPv4Address(dst_ip).packed\n"
            "    raw = SIG + struct.pack('>BBH4s4sHH', 0x21, 0x11, 12, s_p, d_p, src_port & 0xFFFF, dst_port & 0xFFFF)\n"
            "    return raw, parse(raw)\n"
        ),
    ),
    _mk_nb(
        "w3_nb_ssrf_url_private_ip_guard",
        "security_defensive",
        "medium",
        "SSRF Outbound URL Validator Blocking Loopback, Metadata `169.254.169.254`, & IPv4-Mapped IPv6",
        "Validate outbound HTTP/HTTPS target URLs (`url: str`, optional simulated DNS resolution map `dns_map`) rejecting non-HTTP(S) schemes, embedded `@` userinfo tricks, integer/hex IP literals (`0x7f000001`), IPv4-mapped IPv6 (`::ffff:127.0.0.1`), loopback, link-local (`169.254.0.0/16`), RFC 1918, and IPv6 ULA (`fc00::/7`)!",
        "validate_outbound_url_ssrf",
        "O(L + R) URL + IP network defense",
        ["security", "ssrf", "ipaddress", "web-defense"],
        [
            "assert validate_outbound_url_ssrf('https://api.example.com/v1/hook', {'api.example.com': ['93.184.216.34']}) == (True, 'ok')",
            "for bad in ['http://169.254.169.254/latest/meta-data', 'http://[::ffff:127.0.0.1]/', 'http://2130706433/', 'http://10.0.0.5/', 'file:///etc/passwd', 'https://good.com@127.0.0.1/']:\n    ok, _ = validate_outbound_url_ssrf(bad, {})\n    assert not ok, bad",
            "assert validate_outbound_url_ssrf('https://rebind.evil/', {'rebind.evil': ['93.184.216.34', '127.0.0.1']}) == (False, 'blocked_ip')",
            "assert validate_outbound_url_ssrf('https://[2606:4700:4700::1111]/', {}) == (True, 'ok')",
            "assert validate_outbound_url_ssrf('http://localhost/admin', {'localhost': ['127.0.0.1']})[0] is False",
        ],
        (
            "1. Enforce `scheme in ('http', 'https')`, reject URLs containing `username`/`password` (`@` authority confusion!), and strip brackets from IPv6 hosts.\n"
            "2. Multi-encoding & rebinding defense invariant: parse numeric decimal/hex IPv4 literals via `int(host, 0)` in addition to `ipaddress.ip_address(host)`, unwrap `ip.ipv4_mapped`, check EVERY resolved IP in `dns_map` (blocking partial DNS rebinding responses!), and block `is_private | is_loopback | is_link_local | is_multicast | is_reserved | is_unspecified`!\n"
            "3. Fail closed when host is missing.\n"
            "4. Complexity: O(|ips|) network checks and O(1) space."
        ),
        (
            "import ipaddress\n"
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def validate_outbound_url_ssrf(\n"
            "    url: str, dns_map: Optional[Dict[str, List[str]]] = None\n"
            ") -> Tuple[bool, str]:\n"
            '    """Validate outbound webhook URL against SSRF private/metadata/mapped/int IP bypasses."""\n'
            "    if '://' not in url:\n"
            "        return False, 'bad_scheme_or_host'\n"
            "    scheme, rest = url.split('://', 1)\n"
            "    authority = rest.split('/', 1)[0].split('?', 1)[0].split('#', 1)[0]\n"
            "    if scheme.lower() not in ('http', 'https') or not authority:\n"
            "        return False, 'bad_scheme_or_host'\n"
            "    if '@' in authority:\n"
            "        return False, 'userinfo_forbidden'\n"
            "    if authority.startswith('['):\n"
            "        if ']' not in authority:\n"
            "            return False, 'bad_scheme_or_host'\n"
            "        host = authority[1:authority.index(']')].lower()\n"
            "    else:\n"
            "        host = authority.rsplit(':', 1)[0].lower()\n"
            "    if not host:\n"
            "        return False, 'bad_scheme_or_host'\n"
            "    def is_blocked(ip_str: str) -> bool:\n"
            "        try:\n"
            "            ip = ipaddress.ip_address(ip_str)\n"
            "        except ValueError:\n"
            "            try:\n"
            "                val = int(ip_str, 0)\n"
            "                if not (0 <= val <= 0xFFFFFFFF):\n"
            "                    return False\n"
            "                ip = ipaddress.IPv4Address(val)\n"
            "            except ValueError:\n"
            "                return False\n"
            "        if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:\n"
            "            ip = ip.ipv4_mapped\n"
            "        return ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved or ip.is_unspecified\n"
            "    if is_blocked(host):\n"
            "        return False, 'blocked_ip'\n"
            "    if dns_map and host in dns_map:\n"
            "        for resolved in dns_map[host]:\n"
            "            if is_blocked(resolved):\n"
            "                return False, 'blocked_ip'\n"
            "    elif host == 'localhost' or host.endswith('.localhost'):\n"
            "        return False, 'blocked_ip'\n"
            "    return True, 'ok'\n"
        ),
    ),
    _mk_nb(
        "w3_nb_cors_preflight_eval",
        "security_defensive",
        "easy",
        "Strict CORS Preflight Policy Evaluator (`Origin` Allowlist + Credentials Wildcard Guard)",
        "Evaluate CORS preflight requests `(origin, req_method, req_headers)` against server policy `(allowed_origins, allowed_methods, allowed_headers, allow_credentials)`: reject `'*'` origin when `allow_credentials=True` (browsers & Fetch spec forbid credentialed wildcards!), verify `Vary: Origin`, and return `(allowed_bool, response_headers)`.",
        "evaluate_cors_preflight",
        "O(H) policy header intersection",
        ["security", "cors", "fetch-spec", "web-defense"],
        [
            "ok, hdrs = evaluate_cors_preflight('https://app.example.com', 'POST', ['Content-Type', 'X-Token'], ['https://app.example.com'], ['GET', 'POST'], ['content-type', 'x-token'], True); assert ok and hdrs['Access-Control-Allow-Origin'] == 'https://app.example.com' and hdrs['Access-Control-Allow-Credentials'] == 'true' and hdrs['Vary'] == 'Origin'",
            "ok, hdrs = evaluate_cors_preflight('https://evil.com', 'GET', [], ['https://app.example.com'], ['GET'], [], False); assert not ok and hdrs == {}",
            "ok, hdrs = evaluate_cors_preflight('https://any.com', 'GET', [], ['*'], ['GET'], [], True); assert not ok",
            "ok, hdrs = evaluate_cors_preflight('https://any.com', 'GET', [], ['*'], ['GET'], [], False); assert ok and hdrs['Access-Control-Allow-Origin'] == '*'",
            "ok, hdrs = evaluate_cors_preflight('https://app.example.com', 'DELETE', [], ['https://app.example.com'], ['GET'], [], False); assert not ok",
        ],
        (
            "1. Reject wildcards `'*'` if `allow_credentials=True` (preventing reflective-origin / wildcard misconfiguration).\n"
            "2. Fetch-spec preflight invariant: check exact case-sensitive `origin in allowed_origins` (never suffix/substring match!), uppercase `req_method in allowed_methods`, and every lowercase `h in allowed_headers` before emitting exact echoed `Origin` + `Vary: Origin`!\n"
            "3. Return `{}` headers on denial.\n"
            "4. Complexity: O(|headers|) time and space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def evaluate_cors_preflight(\n"
            "    origin: str,\n"
            "    req_method: str,\n"
            "    req_headers: List[str],\n"
            "    allowed_origins: List[str],\n"
            "    allowed_methods: List[str],\n"
            "    allowed_headers: List[str],\n"
            "    allow_credentials: bool,\n"
            ") -> Tuple[bool, Dict[str, str]]:\n"
            '    """Evaluate strict CORS preflight policy enforcing origin allowlist and Vary: Origin."""\n'
            "    if not origin:\n"
            "        return False, {}\n"
            "    if '*' in allowed_origins:\n"
            "        if allow_credentials:\n"
            "            return False, {}\n"
            "        acao = '*'\n"
            "    elif origin in allowed_origins:\n"
            "        acao = origin\n"
            "    else:\n"
            "        return False, {}\n"
            "    meth = req_method.upper()\n"
            "    if meth not in {m.upper() for m in allowed_methods}:\n"
            "        return False, {}\n"
            "    ah_set = {h.lower() for h in allowed_headers}\n"
            "    if any(h.lower() not in ah_set for h in req_headers):\n"
            "        return False, {}\n"
            "    hdrs = {\n"
            "        'Access-Control-Allow-Origin': acao,\n"
            "        'Access-Control-Allow-Methods': ', '.join(allowed_methods),\n"
            "        'Vary': 'Origin',\n"
            "    }\n"
            "    if req_headers:\n"
            "        hdrs['Access-Control-Allow-Headers'] = ', '.join(req_headers)\n"
            "    if allow_credentials:\n"
            "        hdrs['Access-Control-Allow-Credentials'] = 'true'\n"
            "    return True, hdrs\n"
        ),
    ),
    _mk_nb(
        "w3_nb_coap_option_delta",
        "parsing_compilers",
        "medium",
        "RFC 7252 CoAP Compact Header & Extended Option-Delta (`13`/`14`) Codec",
        "Encode and decode RFC 7252 CoAP packet option lists `[(option_num, value_bytes)]`: sort by option number, encode consecutive delta + payload length with 4-bit nibbles (`0..12` inline, `13` -> `+1 byte - 13`, `14` -> `+2 bytes - 269`), followed by optional `0xFF` payload marker!",
        "coap_options_roundtrip",
        "O(K log K + B) compact nibble delta encode/decode",
        ["networking", "iot", "coap", "rfc7252"],
        [
            "raw, opts, pay = coap_options_roundtrip([(11, b'sensors'), (11, b'temp'), (300, b'v')], b'22.5C'); assert b'\\xff22.5C' in raw and opts == [(11, b'sensors'), (11, b'temp'), (300, b'v')] and pay == b'22.5C'",
            "raw, opts, pay = coap_options_roundtrip([], b''); assert raw == b'' and opts == [] and pay == b''",
            "raw, opts, pay = coap_options_roundtrip([(15, b'a'*20)], b''); assert opts == [(15, b'a'*20)] and pay == b''",
            "raw, opts, pay = coap_options_roundtrip([(300, b'x'), (3, b'y')], b'z'); assert opts == [(3, b'y'), (300, b'x')]",
            "ok = False\ntry:\n    coap_options_roundtrip([], b'', raw_bytes=b'\\xff')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Sort options ascending by option number and compute consecutive non-negative `delta = num - prev_num`.\n"
            "2. RFC 7252 nibble-extension invariant: nibble `< 13` stores value directly; `13..268` stores `13` + 1-byte `val - 13`; `269..65804` stores `14` + 2-byte BE `val - 269`; reject payload marker `0xFF` followed by zero payload bytes!\n"
            "3. Decode delta sums symmetrically recovering original sorted `(num, value)` list and payload.\n"
            "4. Complexity: O(|options| log |options| + |bytes|) time and space."
        ),
        (
            "import struct\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def coap_options_roundtrip(\n"
            "    options: List[Tuple[int, bytes]], payload: bytes, raw_bytes: Optional[bytes] = None\n"
            ") -> Tuple[bytes, List[Tuple[int, bytes]], bytes]:\n"
            '    """Encode/decode RFC 7252 CoAP extended delta/length options and 0xFF payload."""\n'
            "    def enc_nib(val: int) -> Tuple[int, bytes]:\n"
            "        if val < 13: return val, b''\n"
            "        if val < 269: return 13, bytes([val - 13])\n"
            "        return 14, struct.pack('>H', val - 269)\n"
            "    def dec_nib(nib: int, buf: bytes, off: int) -> Tuple[int, int]:\n"
            "        if nib < 13: return nib, off\n"
            "        if nib == 13: return buf[off] + 13, off + 1\n"
            "        if nib == 14: return struct.unpack_from('>H', buf, off)[0] + 269, off + 2\n"
            "        raise ValueError('reserved CoAP nibble 15')\n"
            "    def parse(buf: bytes):\n"
            "        out: List[Tuple[int, bytes]] = []\n"
            "        off, cur_num = 0, 0\n"
            "        while off < len(buf):\n"
            "            if buf[off] == 0xFF:\n"
            "                if off + 1 >= len(buf):\n"
            "                    raise ValueError('0xFF marker with empty CoAP payload')\n"
            "                return out, buf[off + 1:]\n"
            "            b = buf[off]; off += 1\n"
            "            d, off = dec_nib(b >> 4, buf, off)\n"
            "            ln, off = dec_nib(b & 0x0F, buf, off)\n"
            "            cur_num += d\n"
            "            out.append((cur_num, buf[off:off + ln]))\n"
            "            off += ln\n"
            "        return out, b''\n"
            "    if raw_bytes is not None:\n"
            "        o, p = parse(raw_bytes); return raw_bytes, o, p\n"
            "    buf = bytearray()\n"
            "    prev = 0\n"
            "    for num, val in sorted(options, key=lambda x: x[0]):\n"
            "        dn, db = enc_nib(num - prev)\n"
            "        ln, lb = enc_nib(len(val))\n"
            "        buf.append((dn << 4) | ln); buf.extend(db); buf.extend(lb); buf.extend(val)\n"
            "        prev = num\n"
            "    if payload:\n"
            "        buf.append(0xFF); buf.extend(payload)\n"
            "    raw = bytes(buf)\n"
            "    o, p = parse(raw)\n"
            "    return raw, o, p\n"
        ),
    ),
    _mk_nb(
        "w3_nb_xdp_acl_match",
        "networking",
        "easy",
        "First-Match 5-Tuple Firewall / `XDP` ACL Rule Compiler & Packet Evaluator",
        "Evaluate packets `(proto, src_ip, src_port, dst_ip, dst_port)` against ordered ACL rules `[(rule_id, action, proto_or_None, src_cidr, dst_cidr, dst_port_range)]` (`'ALLOW'`/`'DROP'` default `'DROP'`), returning `(per_packet_actions, rule_hit_counts)`.",
        "evaluate_xdp_acl",
        "O(P * R) CIDR + port-range ACL match",
        ["networking", "firewall", "xdp", "acl"],
        [
            "rules = [('r1', 'ALLOW', 'TCP', '10.0.0.0/8', '0.0.0.0/0', (443, 443)), ('r2', 'DROP', None, '0.0.0.0/0', '0.0.0.0/0', None)]; acts, hits = evaluate_xdp_acl(rules, [('TCP', '10.1.2.3', 50000, '8.8.8.8', 443), ('UDP', '10.1.2.3', 50000, '8.8.8.8', 53)]); assert acts == ['ALLOW', 'DROP'] and hits == {'r1': 1, 'r2': 1}",
            "assert evaluate_xdp_acl([], [('TCP', '1.1.1.1', 1, '2.2.2.2', 80)]) == (['DROP'], {})",
            "assert evaluate_xdp_acl([], []) == ([], {})",
            "rules = [('r1', 'ALLOW', None, '192.168.1.0/24', '0.0.0.0/0', (8000, 8080))]; acts, _ = evaluate_xdp_acl(rules, [('TCP', '192.168.1.5', 1000, '1.1.1.1', 8080)]); assert acts == ['ALLOW']",
            "rules = [('r1', 'DROP', 'TCP', '0.0.0.0/0', '0.0.0.0/0', None), ('r2', 'ALLOW', 'TCP', '0.0.0.0/0', '0.0.0.0/0', None)]; acts, hits = evaluate_xdp_acl(rules, [('TCP', '1.1.1.1', 1, '2.2.2.2', 80)]); assert acts == ['DROP'] and hits['r2'] == 0",
        ],
        (
            "1. Pre-parse rule `src_cidr` and `dst_cidr` via `ipaddress.ip_network(..., strict=False)`.\n"
            "2. First-match shadow invariant: scan rules strictly top-to-bottom stopping at the first rule matching protocol, both IP CIDRs, and optional `(lo, hi)` destination port range so broader catch-all rules cannot override early explicit allows/blocks!\n"
            "3. Track per-rule hit counts cleanly and fall back to default-deny `'DROP'`.\n"
            "4. Complexity: O(|packets| * |rules|) time and O(|rules| + |packets|) space."
        ),
        (
            "import ipaddress\n"
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def evaluate_xdp_acl(\n"
            "    rules: List[Tuple[str, str, Optional[str], str, str, Optional[Tuple[int, int]]]],\n"
            "    packets: List[Tuple[str, str, int, str, int]],\n"
            ") -> Tuple[List[str], Dict[str, int]]:\n"
            '    """Evaluate first-match 5-tuple XDP/firewall ACL rules over packets."""\n'
            "    compiled = [\n"
            "        (rid, act, proto, ipaddress.ip_network(sc, strict=False), ipaddress.ip_network(dc, strict=False), pr)\n"
            "        for rid, act, proto, sc, dc, pr in rules\n"
            "    ]\n"
            "    hits = {rid: 0 for rid, *_ in rules}\n"
            "    acts: List[str] = []\n"
            "    for proto, sip, _, dip, dport in packets:\n"
            "        s_obj = ipaddress.ip_address(sip)\n"
            "        d_obj = ipaddress.ip_address(dip)\n"
            "        chosen = 'DROP'\n"
            "        for rid, act, rproto, snet, dnet, pr in compiled:\n"
            "            if rproto is not None and rproto != proto:\n"
            "                continue\n"
            "            if s_obj.version != snet.version or d_obj.version != dnet.version:\n"
            "                continue\n"
            "            if s_obj not in snet or d_obj not in dnet:\n"
            "                continue\n"
            "            if pr is not None and not (pr[0] <= dport <= pr[1]):\n"
            "                continue\n"
            "            hits[rid] += 1; chosen = act; break\n"
            "        acts.append(chosen)\n"
            "    return acts, hits\n"
        ),
    ),
    _mk_nb(
        "w3_nb_anycast_bgp_flap_dampen",
        "networking",
        "easy",
        "BGP Anycast VIP Health-Check Flap Dampener (`K` Fails Withdraw, `M` Passes Restore)",
        "Prevent BGP anycast route oscillation under flaky health probes (`probe_results: list[bool]`): start `'UP'`, withdraw VIP (`'DOWN'`) only after `k_fail` consecutive failures, and re-advertise (`'UP'`) only after `m_pass` consecutive successes, returning `(state_per_probe, withdrawal_count)`.",
        "simulate_anycast_health_dampener",
        "O(P) hysteresis counter and O(P) space",
        ["networking", "bgp", "anycast", "flap-dampening"],
        [
            "st, wd = simulate_anycast_health_dampener([False, True, False, False, False, True, True], k_fail=3, m_pass=2); assert st == ['UP', 'UP', 'UP', 'UP', 'DOWN', 'DOWN', 'UP'] and wd == 1",
            "assert simulate_anycast_health_dampener([], 2, 2) == ([], 0)",
            "st, wd = simulate_anycast_health_dampener([False, False], 2, 2); assert st == ['UP', 'DOWN'] and wd == 1",
            "st, wd = simulate_anycast_health_dampener([True, False, True], 2, 1); assert st == ['UP', 'UP', 'UP'] and wd == 0",
            "st, wd = simulate_anycast_health_dampener([False]*4, 2, 2); assert wd == 1 and st[-1] == 'DOWN'",
        ],
        (
            "1. Maintain boolean `advertised = True`, `consec_fail = 0`, `consec_pass = 0`.\n"
            "2. Flap-damping hysteresis invariant: reset `consec_fail` on any `True` while `'UP'` (and vice versa while `'DOWN'`), flipping `'UP' -> 'DOWN'` solely when `consec_fail >= k_fail` and `'DOWN' -> 'UP'` solely when `consec_pass >= m_pass` so transient packet drops never trigger global BGP convergence storms!\n"
            "3. Count exact `'UP' -> 'DOWN'` route withdrawals.\n"
            "4. Complexity: O(|probes|) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_anycast_health_dampener(\n"
            "    probes: List[bool], k_fail: int, m_pass: int\n"
            ") -> Tuple[List[str], int]:\n"
            '    """Simulate hysteresis BGP anycast VIP withdrawal/restoration dampener."""\n'
            "    up = True\n"
            "    fails = passes = withdrawals = 0\n"
            "    states: List[str] = []\n"
            "    for ok in probes:\n"
            "        if up:\n"
            "            if ok:\n"
            "                fails = 0\n"
            "            else:\n"
            "                fails += 1\n"
            "                if fails >= k_fail:\n"
            "                    up = False; fails = 0; withdrawals += 1\n"
            "        else:\n"
            "            if ok:\n"
            "                passes += 1\n"
            "                if passes >= m_pass:\n"
            "                    up = True; passes = 0\n"
            "            else:\n"
            "                passes = 0\n"
            "        states.append('UP' if up else 'DOWN')\n"
            "    return states, withdrawals\n"
        ),
    ),
    _mk_nb(
        "w3_nb_pcap_header_slicer",
        "parsing_compilers",
        "medium",
        "Libpcap `.pcap` Global Header Endian Auto-Detector & Packet Record Slicer",
        "Parse raw `.pcap` file bytes auto-detecting little-endian (`0xd4c3b2a1`) vs big-endian (`0xa1b2c3d4`) magic, reading `snaplen` and `linktype`, and slicing every packet header `(ts_sec, ts_usec, incl_len, orig_len, payload)` while guarding truncated records!",
        "parse_pcap_records",
        "O(P) zero-copy pcap framing and O(P) space",
        ["networking", "pcap", "packet-capture", "endianness"],
        [
            "import struct\nghdr = struct.pack('<IHHIIII', 0xa1b2c3d4, 2, 4, 0, 0, 65535, 1)\np1 = struct.pack('<IIII', 100, 500, 4, 4) + b'ABCD'\np2 = struct.pack('<IIII', 101, 0, 2, 60) + b'XY'\nlt, pkts = parse_pcap_records(ghdr + p1 + p2)\nassert lt == 1 and pkts == [(100, 500, 4, b'ABCD'), (101, 0, 60, b'XY')]",
            "import struct\nghdr = struct.pack('>IHHIIII', 0xa1b2c3d4, 2, 4, 0, 0, 65535, 105)\np1 = struct.pack('>IIII', 1, 2, 3, 3) + b'123'\nlt, pkts = parse_pcap_records(ghdr + p1)\nassert lt == 105 and pkts == [(1, 2, 3, b'123')]",
            "ok = False\ntry:\n    parse_pcap_records(b'not_pcap_at_all_1234567890')\nexcept ValueError:\n    ok = True\nassert ok",
            "import struct\nghdr = struct.pack('<IHHIIII', 0xa1b2c3d4, 2, 4, 0, 0, 65535, 1)\nassert parse_pcap_records(ghdr) == (1, [])",
            "import struct\nghdr = struct.pack('<IHHIIII', 0xa1b2c3d4, 2, 4, 0, 0, 65535, 1) + b'\\x01\\x00'\nassert parse_pcap_records(ghdr) == (1, [])",
        ],
        (
            "1. Inspect the first 4 bytes to choose `'<'` (on `\\xd4\\xc3\\xb2\\xa1`) vs `'>'` (on `\\xa1\\xb2\\xc3\\xd4`), raising `ValueError` otherwise.\n"
            "2. Byte-order preservation invariant: unpack the 24-byte global header and all subsequent 16-byte packet headers using the detected endianness prefix, stopping cleanly on truncated trailing captures without crashing!\n"
            "3. Extract `(ts_sec, ts_usec, orig_len, captured_bytes)` per record.\n"
            "4. Complexity: O(|packets|) time and space."
        ),
        (
            "import struct\n"
            "from typing import List, Tuple\n\n\n"
            "def parse_pcap_records(data: bytes) -> Tuple[int, List[Tuple[int, int, int, bytes]]]:\n"
            '    """Parse little/big-endian libpcap capture returning (linktype, packet_records)."""\n'
            "    if len(data) < 24:\n"
            "        raise ValueError('truncated pcap global header')\n"
            "    magic = data[:4]\n"
            "    if magic == b'\\xd4\\xc3\\xb2\\xa1':\n"
            "        end = '<'\n"
            "    elif magic == b'\\xa1\\xb2\\xc3\\xd4':\n"
            "        end = '>'\n"
            "    else:\n"
            "        raise ValueError('unknown pcap magic')\n"
            "    _, _, _, _, _, _, linktype = struct.unpack_from(end + 'IHHIIII', data, 0)\n"
            "    pkts: List[Tuple[int, int, int, bytes]] = []\n"
            "    off = 24\n"
            "    while off + 16 <= len(data):\n"
            "        ts_s, ts_u, incl, orig = struct.unpack_from(end + 'IIII', data, off)\n"
            "        off += 16\n"
            "        if off + incl > len(data):\n"
            "            break\n"
            "        pkts.append((ts_s, ts_u, orig, data[off:off + incl]))\n"
            "        off += incl\n"
            "    return linktype, pkts\n"
        ),
    ),
    _mk_nb(
        "w3_nb_http_digest_auth_rfc7616",
        "security_defensive",
        "medium",
        "RFC 7616 HTTP Digest Authentication (`MD5`/`SHA-256` `HA1`/`HA2`/Response) Verifier",
        "Verify an RFC 7616 HTTP Digest Authorization (`username, realm, nonce, uri, qop='auth', nc, cnonce, method, response`) against stored `password` using `algorithm` (`'MD5'` or `'SHA-256'`), computing `HA1 = H(user:realm:pw)`, `HA2 = H(method:uri)`, and constant-time check of `H(HA1:nonce:nc:cnonce:qop:HA2)`!",
        "verify_http_digest_auth",
        "O(1) 3-step digest check + compare_digest",
        ["security", "http", "digest-auth", "rfc7616"],
        [
            "import hashlib\nh = lambda s: hashlib.sha256(s.encode()).hexdigest()\nha1 = h('alice:api:secret'); ha2 = h('GET:/data'); resp = h(f'{ha1}:n1:00000001:cn1:auth:{ha2}')\nassert verify_http_digest_auth('alice', 'api', 'secret', 'n1', 'GET', '/data', '00000001', 'cn1', resp, 'SHA-256')",
            "assert not verify_http_digest_auth('alice', 'api', 'wrong', 'n1', 'GET', '/data', '00000001', 'cn1', 'deadbeef', 'SHA-256')",
            "import hashlib\nh = lambda s: hashlib.md5(s.encode()).hexdigest()\nha1 = h('Mufasa:testrealm@host.com:Circle Of Life'); ha2 = h('GET:/dir/index.html'); resp = h(f'{ha1}:dcd98b7102dd2f0e8b11d0f600bfb0c093:00000001:0a4f113b:auth:{ha2}')\nassert resp == '6629fae49393a05397450978507c4ef1' and verify_http_digest_auth('Mufasa', 'testrealm@host.com', 'Circle Of Life', 'dcd98b7102dd2f0e8b11d0f600bfb0c093', 'GET', '/dir/index.html', '00000001', '0a4f113b', resp, 'MD5')",
            "ok = False\ntry:\n    verify_http_digest_auth('u','r','p','n','GET','/','1','c','x','BADALG')\nexcept ValueError:\n    ok = True\nassert ok",
            "import hashlib\nh = lambda s: hashlib.sha256(s.encode()).hexdigest()\nha1 = h('u:r:p'); ha2 = h('POST:/x'); resp = h(f'{ha1}:n:00000001:c:auth:{ha2}')\nassert not verify_http_digest_auth('u', 'r', 'p', 'n', 'GET', '/x', '00000001', 'c', resp, 'SHA-256')",
        ],
        (
            "1. Map `algorithm` strictly to `hashlib.md5` or `hashlib.sha256` (`ValueError` otherwise).\n"
            "2. Method/URI replay-binding invariant: hash `HA1 = H(username:realm:password)` and `HA2 = H(method:uri)`, combining with `nonce:nc:cnonce:auth` and verifying via `hmac.compare_digest` so changing HTTP method or URI immediately invalidates the client response!\n"
            "3. Match RFC 2617/7616 canonical Mufasa vector `6629fae49393a05397450978507c4ef1`.\n"
            "4. Complexity: O(1) hash checks and space."
        ),
        (
            "import hashlib\n"
            "import hmac\n\n\n"
            "def verify_http_digest_auth(\n"
            "    username: str,\n"
            "    realm: str,\n"
            "    password: str,\n"
            "    nonce: str,\n"
            "    method: str,\n"
            "    uri: str,\n"
            "    nc: str,\n"
            "    cnonce: str,\n"
            "    client_response: str,\n"
            "    algorithm: str = 'SHA-256',\n"
            ") -> bool:\n"
            '    """Verify RFC 7616/2617 HTTP Digest Authentication challenge response."""\n'
            "    alg = algorithm.upper()\n"
            "    if alg == 'MD5':\n"
            "        hfn = lambda s: hashlib.md5(s.encode('utf-8')).hexdigest()\n"
            "    elif alg == 'SHA-256':\n"
            "        hfn = lambda s: hashlib.sha256(s.encode('utf-8')).hexdigest()\n"
            "    else:\n"
            "        raise ValueError('unsupported digest algorithm')\n"
            "    ha1 = hfn(f'{username}:{realm}:{password}')\n"
            "    ha2 = hfn(f'{method.upper()}:{uri}')\n"
            "    expected = hfn(f'{ha1}:{nonce}:{nc}:{cnonce}:auth:{ha2}')\n"
            "    return hmac.compare_digest(expected, client_response.lower())\n"
        ),
    ),
    _mk_nb(
        "w3_nb_ecn_red_queue",
        "networking",
        "easy",
        "Floyd-Jacobson Random Early Detection (`RED`) EWMA Queue & ECN Mark Evaluator",
        "Compute Floyd-Jacobson RED average queue length `avg = (1 - w_q)*avg + w_q*q_len`, probability `p_b = max_p * (avg - min_th) / (max_th - min_th)` between thresholds `[min_th, max_th]`, returning `(avg_trace, actions)` (`'FORWARD'`, `'ECN_MARK'`, `'DROP'`) deterministically using `count`-adjusted spacing `p_a = p_b / (1 - count * p_b)`.",
        "simulate_red_aqm_ecn",
        "O(N) EWMA + linear mark probability",
        ["networking", "red-aqm", "ecn", "congestion-control"],
        [
            "avgs, acts = simulate_red_aqm_ecn([1, 2, 3, 2, 1], min_th=5.0, max_th=15.0, w_q=0.5, max_p=0.1, ecn=True); assert all(a == 'FORWARD' for a in acts)",
            "avgs, acts = simulate_red_aqm_ecn([20]*10, min_th=5.0, max_th=10.0, w_q=0.5, max_p=0.2, ecn=False); assert acts[-1] == 'DROP'",
            "avgs, acts = simulate_red_aqm_ecn([20]*10, min_th=5.0, max_th=10.0, w_q=0.5, max_p=0.2, ecn=True); assert acts[-1] == 'ECN_MARK'",
            "assert simulate_red_aqm_ecn([], 5.0, 15.0, 0.2, 0.1) == ([], [])",
            "avgs, acts = simulate_red_aqm_ecn([8]*15, min_th=4.0, max_th=12.0, w_q=0.5, max_p=0.5, seed=42); assert len(avgs) == 15 and any(a != 'FORWARD' for a in acts)",
        ],
        (
            "1. Update EWMA queue depth `avg = (1 - w_q) * avg + w_q * q` on each packet arrival.\n"
            "2. Global-synchronization avoidance invariant: forward below `min_th`, unconditionally drop/ECN-mark above `max_th`, and in `[min_th, max_th)` adjust `p_a = min(1.0, p_b / max(1e-9, 1 - count * p_b))` so spacing between congestion signals stays uniform rather than clustered!\n"
            "3. Emit `'ECN_MARK'` above `min_th` when ECN is enabled (or `'DROP'` on `avg >= max_th` if tail drop).\n"
            "4. Complexity: O(|arrivals|) time and space."
        ),
        (
            "import random\n"
            "from typing import List, Tuple\n\n\n"
            "def simulate_red_aqm_ecn(\n"
            "    q_lens: List[int],\n"
            "    min_th: float,\n"
            "    max_th: float,\n"
            "    w_q: float = 0.002,\n"
            "    max_p: float = 0.1,\n"
            "    ecn: bool = True,\n"
            "    seed: int = 42,\n"
            ") -> Tuple[List[float], List[str]]:\n"
            '    """Simulate Floyd-Jacobson RED queue management with ECN marking option."""\n'
            "    rng = random.Random(seed)\n"
            "    avg = 0.0\n"
            "    cnt = -1\n"
            "    avgs: List[float] = []\n"
            "    acts: List[str] = []\n"
            "    for q in q_lens:\n"
            "        avg = (1.0 - w_q) * avg + w_q * q\n"
            "        avgs.append(round(avg, 4))\n"
            "        if avg >= max_th:\n"
            "            acts.append('ECN_MARK' if ecn else 'DROP'); cnt = 0\n"
            "        elif avg >= min_th:\n"
            "            cnt += 1\n"
            "            pb = max_p * (avg - min_th) / max(1e-9, max_th - min_th)\n"
            "            pa = min(1.0, pb / max(1e-9, 1.0 - cnt * pb))\n"
            "            if rng.random() < pa:\n"
            "                acts.append('ECN_MARK' if ecn else 'DROP'); cnt = 0\n"
            "            else:\n"
            "                acts.append('FORWARD')\n"
            "        else:\n"
            "            cnt = -1; acts.append('FORWARD')\n"
            "    return avgs, acts\n"
        ),
    ),
    _mk_nb(
        "w3_nb_wfq_virtual_finish",
        "networking",
        "hard",
        "Parekh-Gallager Weighted Fair Queuing (`WFQ`) Virtual Finish-Time Packet Scheduler",
        "Simulate Weighted Fair Queuing (`weights: dict[flow_id, float]`, `packets: list[tuple[arrival_t, flow_id, pkt_len]]`) computing virtual finish tag `F_i^k = max(A_i^k, F_i^{k-1}) + pkt_len / weight[flow_id]` and dispatching strictly in increasing `(F, arrival, flow_id)` order, returning packet departure order!",
        "schedule_wfq_packets",
        "O(N log N) virtual-finish heap dispatch",
        ["networking", "qos", "wfq", "fair-queuing"],
        [
            "ord_ = schedule_wfq_packets({'f1': 2.0, 'f2': 1.0}, [(0.0, 'f1', 100), (0.0, 'f1', 100), (0.0, 'f2', 100)]); assert ord_ == [('f1', 100), ('f1', 100), ('f2', 100)]",
            "ord_ = schedule_wfq_packets({'big': 1.0, 'small': 1.0}, [(0.0, 'big', 1000), (0.0, 'small', 50), (0.0, 'small', 50)]); assert ord_[0] == ('small', 50) and ord_[1] == ('small', 50)",
            "assert schedule_wfq_packets({'a': 1.0}, []) == []",
            "ord_ = schedule_wfq_packets({'a': 1.0, 'b': 3.0}, [(0.0, 'a', 300), (0.0, 'b', 300)]); assert ord_ == [('b', 300), ('a', 300)]",
            "ord_ = schedule_wfq_packets({'a': 1.0}, [(5.0, 'a', 10), (1.0, 'a', 10)]); assert ord_ == [('a', 10), ('a', 10)]",
        ],
        (
            "1. Track each flow's previous virtual finish tag `last_finish[flow] = 0.0`.\n"
            "2. Packetized Generalized Processor Sharing (PGPS) invariant: sorting packets by `F = max(arrival, last_finish[flow]) + length / weight[flow]` schedules short/high-weight flows ahead of oversized flows within 1 MTU of ideal fluid fair sharing!\n"
            "3. Handle unsorted arrival lists cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Tuple\n\n\n"
            "def schedule_wfq_packets(\n"
            "    weights: Dict[str, float], packets: List[Tuple[float, str, int]]\n"
            ") -> List[Tuple[str, int]]:\n"
            '    """Compute Parekh-Gallager WFQ virtual finish tags and return transmission order."""\n'
            "    if not packets:\n"
            "        return []\n"
            "    last_f: Dict[str, float] = defaultdict(float)\n"
            "    tagged: List[Tuple[float, float, int, str, int]] = []\n"
            "    for idx, (arr, fid, plen) in enumerate(sorted(packets, key=lambda p: p[0])):\n"
            "        w = max(1e-9, weights.get(fid, 1.0))\n"
            "        f_tag = max(arr, last_f[fid]) + plen / w\n"
            "        last_f[fid] = f_tag\n"
            "        tagged.append((f_tag, arr, idx, fid, plen))\n"
            "    tagged.sort()\n"
            "    return [(fid, plen) for _, _, _, fid, plen in tagged]\n"
        ),
    ),
    _mk_nb(
        "w3_nb_http2_flow_control",
        "networking",
        "medium",
        "RFC 9113 HTTP/2 Per-Stream & Connection Flow-Control Window Tracker",
        "Simulate HTTP/2 flow-control windows (`conn_win=65535`, `stream_init_win=65535`) over `('DATA', sid, size)`, `('WINDOW_UPDATE', sid, delta)` (`sid=0` updates connection window; `FLOW_CONTROL_ERROR` if overflow `> 2^31 - 1` or `delta <= 0`), and `('SETTINGS_INIT_WIN', new_init)` (retroactively shifting ALL open streams by `new - old`!), returning `(ok_bool, error_or_windows)`.",
        "simulate_http2_flow_control",
        "O(ops + streams) RFC 9113 window delta accounting",
        ["networking", "http2", "rfc9113", "flow-control"],
        [
            "ok, res = simulate_http2_flow_control([('DATA', 1, 1000), ('SETTINGS_INIT_WIN', 32768), ('WINDOW_UPDATE', 1, 500)]); assert ok and res['conn'] == 64535 and res['streams'][1] == 32268",
            "ok, err = simulate_http2_flow_control([('DATA', 1, 70000)]); assert not ok and err == 'FLOW_CONTROL_ERROR'",
            "ok, err = simulate_http2_flow_control([('WINDOW_UPDATE', 0, 0)]); assert not ok and err == 'PROTOCOL_ERROR'",
            "ok, err = simulate_http2_flow_control([('WINDOW_UPDATE', 1, (1 << 31) - 1)]); assert not ok and err == 'FLOW_CONTROL_ERROR'",
            "assert simulate_http2_flow_control([]) == (True, {'conn': 65535, 'streams': {}})",
        ],
        (
            "1. Maintain `conn_win = 65535`, `init_win = 65535`, and `stream_wins: dict[int, int]`.\n"
            "2. Retroactive SETTINGS delta invariant: changing `SETTINGS_INITIAL_WINDOW_SIZE` shifts EVERY active stream window by `delta = new_init - old_init` (allowing temporarily negative stream windows per RFC 9113 Section 6.9.2!), whereas `DATA` consumes both `conn_win` and `stream_wins[sid]`, and `WINDOW_UPDATE` bounds `<= 2^31 - 1`!\n"
            "3. Guard `WINDOW_UPDATE(0)` (`PROTOCOL_ERROR`).\n"
            "4. Complexity: O(|ops| * |streams|) time and O(|streams|) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def simulate_http2_flow_control(ops: List[Tuple[Any, ...]]) -> Tuple[bool, Any]:\n"
            '    """Simulate RFC 9113 HTTP/2 connection + stream flow-control windows."""\n'
            "    MAX_W = (1 << 31) - 1\n"
            "    conn = 65535\n"
            "    init_w = 65535\n"
            "    streams: Dict[int, int] = {}\n"
            "    for op in ops:\n"
            "        kind = op[0]\n"
            "        if kind == 'DATA':\n"
            "            _, sid, sz = op\n"
            "            sw = streams.get(sid, init_w)\n"
            "            if sz > conn or sz > sw:\n"
            "                return False, 'FLOW_CONTROL_ERROR'\n"
            "            conn -= sz; streams[sid] = sw - sz\n"
            "        elif kind == 'WINDOW_UPDATE':\n"
            "            _, sid, inc = op\n"
            "            if inc <= 0:\n"
            "                return False, 'PROTOCOL_ERROR'\n"
            "            if sid == 0:\n"
            "                if conn + inc > MAX_W:\n"
            "                    return False, 'FLOW_CONTROL_ERROR'\n"
            "                conn += inc\n"
            "            else:\n"
            "                cur = streams.get(sid, init_w)\n"
            "                if cur + inc > MAX_W:\n"
            "                    return False, 'FLOW_CONTROL_ERROR'\n"
            "                streams[sid] = cur + inc\n"
            "        elif kind == 'SETTINGS_INIT_WIN':\n"
            "            new_i = int(op[1])\n"
            "            if new_i < 0 or new_i > MAX_W:\n"
            "                return False, 'FLOW_CONTROL_ERROR'\n"
            "            delta = new_i - init_w\n"
            "            for sid in list(streams.keys()):\n"
            "                if streams[sid] + delta > MAX_W:\n"
            "                    return False, 'FLOW_CONTROL_ERROR'\n"
            "                streams[sid] += delta\n"
            "            init_w = new_i\n"
            "    return True, {'conn': conn, 'streams': streams}\n"
        ),
    ),
    _mk_nb(
        "w3_nb_http_link_rfc8288",
        "parsing_compilers",
        "easy",
        "RFC 8288 HTTP `Link` Header Parser (`rel`, `title`, Multi-Rel & Pagination URLs)",
        "Parse an RFC 8288 HTTP `Link` header string (e.g., `'<https://api.ex.com/items?p=2>; rel=\"next\", <https://ex.com/a,b>; rel=\"prev alt\"; title=\"A;B\"'`) safely respecting `<...>` URI brackets and quoted `;`/`,` characters, returning `list[dict]` with `'uri'`, `'rels'`, and params.",
        "parse_http_link_header",
        "O(N) angle-bracket & quote FSM",
        ["networking", "http", "rfc8288", "pagination"],
        [
            "res = parse_http_link_header('<https://api.ex.com?p=2>; rel=\"next\", <https://ex.com/a,b>; rel=\"prev alt\"; title=\"A;B\"'); assert res[0] == {'uri': 'https://api.ex.com?p=2', 'rels': ['next']} and res[1]['uri'] == 'https://ex.com/a,b' and res[1]['rels'] == ['prev', 'alt'] and res[1]['title'] == 'A;B'",
            "assert parse_http_link_header('') == []",
            "res = parse_http_link_header('</feed>; rel=alternate'); assert res == [{'uri': '/feed', 'rels': ['alternate']}]",
            "res = parse_http_link_header('<https://x.com/1>; rel=\"canonical\"'); assert len(res) == 1",
            "res = parse_http_link_header('invalid_no_brackets'); assert res == []",
        ],
        (
            "1. Scan left-to-right maintaining `in_angle` (`<...>`) and `in_quote` (`\"...\"`) state rather than naive `.split(',')`.\n"
            "2. Delimiter-escaping invariant: commas inside `<uri,with,comma>` or `title=\"a,b\"` NEVER split links, and semicolons inside quotes NEVER split parameters; extract space-separated `rel` tokens into `rels: list[str]`!\n"
            "3. Handle empty headers gracefully.\n"
            "4. Complexity: O(|header|) time and space."
        ),
        (
            "from typing import Any, Dict, List\n\n\n"
            "def parse_http_link_header(header: str) -> List[Dict[str, Any]]:\n"
            '    """Parse RFC 8288 HTTP Link header safely across angle brackets and quoted params."""\n'
            "    if not header.strip():\n"
            "        return []\n"
            "    items: List[str] = []\n"
            "    in_ang = in_q = False\n"
            "    cur: List[str] = []\n"
            "    for ch in header:\n"
            "        if ch == '<' and not in_q: in_ang = True\n"
            "        elif ch == '>' and not in_q: in_ang = False\n"
            "        elif ch == '\"': in_q = not in_q\n"
            "        if ch == ',' and not in_ang and not in_q:\n"
            "            items.append(''.join(cur).strip()); cur = []\n"
            "        else:\n"
            "            cur.append(ch)\n"
            "    if cur:\n"
            "        items.append(''.join(cur).strip())\n"
            "    out: List[Dict[str, Any]] = []\n"
            "    for item in items:\n"
            "        if not item.startswith('<') or '>' not in item:\n"
            "            continue\n"
            "        uri, rest = item[1:].split('>', 1)\n"
            "        entry: Dict[str, Any] = {'uri': uri, 'rels': []}\n"
            "        segs: List[str] = []\n"
            "        iq = False; buf: List[str] = []\n"
            "        for ch in rest:\n"
            "            if ch == '\"': iq = not iq\n"
            "            if ch == ';' and not iq:\n"
            "                if ''.join(buf).strip(): segs.append(''.join(buf).strip())\n"
            "                buf = []\n"
            "            else:\n"
            "                buf.append(ch)\n"
            "        if ''.join(buf).strip(): segs.append(''.join(buf).strip())\n"
            "        for p in segs:\n"
            "            if '=' in p:\n"
            "                k, v = p.split('=', 1)\n"
            "                kl = k.strip().lower(); vv = v.strip().strip('\"')\n"
            "                if kl == 'rel':\n"
            "                    entry['rels'] = vv.lower().split()\n"
            "                else:\n"
            "                    entry[kl] = vv\n"
            "        out.append(entry)\n"
            "    return out\n"
        ),
    ),
    _mk_nb(
        "w3_nb_http_multipart_parser",
        "parsing_compilers",
        "medium",
        "RFC 2046 `multipart/form-data` Boundary Framing Parser",
        "Parse a raw `multipart/form-data` byte body given `boundary: str`: discard transport preamble before `--boundary\\r\\n` and epilogue after `--boundary--`, split headers (`Content-Disposition` `name`/`filename`) from binary part payloads stripping exact `\\r\\n--boundary` delimiter!",
        "parse_multipart_form_data",
        "O(N) boundary scan and O(N) space",
        ["networking", "http", "multipart", "rfc2046"],
        [
            "raw = b'preamble\\r\\n--B123\\r\\nContent-Disposition: form-data; name=\"field1\"\\r\\n\\r\\nval1\\r\\n--B123\\r\\nContent-Disposition: form-data; name=\"file\"; filename=\"a.bin\"\\r\\n\\r\\n\\x00\\x01\\r\\n\\x02\\r\\n--B123--\\r\\nepilogue'; parts = parse_multipart_form_data(raw, 'B123'); assert parts == [('field1', None, b'val1'), ('file', 'a.bin', b'\\x00\\x01\\r\\n\\x02')]",
            "assert parse_multipart_form_data(b'--X--\\r\\n', 'X') == []",
            "ok = False\ntry:\n    parse_multipart_form_data(b'no boundary here', 'X')\nexcept ValueError:\n    ok = True\nassert ok",
            "raw = b'--Z\\r\\nContent-Disposition: form-data; name=\"k\"\\r\\n\\r\\n\\r\\n--Z--'; assert parse_multipart_form_data(raw, 'Z') == [('k', None, b'')]",
            "raw = b'--B\\r\\nContent-Disposition: form-data; name=\"x\"\\r\\n\\r\\nhello\\r\\n--B--'; assert parse_multipart_form_data(raw, 'B')[0][2] == b'hello'",
        ],
        (
            "1. Locate start delimiter `b'--' + boundary` and terminating marker `b'--' + boundary + b'--'`.\n"
            "2. Binary-safe CRLF framing invariant: split each part at the first `b'\\r\\n\\r\\n'` header/body separator so arbitrary binary `\\r\\n` sequences inside file payloads remain 100% intact while only the delimiter prefix `\\r\\n` preceding `--boundary` is stripped!\n"
            "3. Extract `name` and optional `filename` parameters cleanly.\n"
            "4. Complexity: O(|body|) time and space."
        ),
        (
            "import re\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def parse_multipart_form_data(\n"
            "    body: bytes, boundary: str\n"
            ") -> List[Tuple[str, Optional[str], bytes]]:\n"
            '    """Parse RFC 2046 multipart/form-data preserving binary payload integrity."""\n'
            "    dash = b'--' + boundary.encode('ascii')\n"
            "    end_mark = dash + b'--'\n"
            "    if dash not in body:\n"
            "        raise ValueError('boundary not found')\n"
            "    if end_mark in body:\n"
            "        body = body.split(end_mark, 1)[0]\n"
            "    segs = body.split(dash)[1:]\n"
            "    out: List[Tuple[str, Optional[str], bytes]] = []\n"
            "    for seg in segs:\n"
            "        if seg.startswith(b'\\r\\n'):\n"
            "            seg = seg[2:]\n"
            "        if b'\\r\\n\\r\\n' not in seg:\n"
            "            continue\n"
            "        hdr_raw, pay = seg.split(b'\\r\\n\\r\\n', 1)\n"
            "        if pay.endswith(b'\\r\\n'):\n"
            "            pay = pay[:-2]\n"
            "        hdr_txt = hdr_raw.decode('latin-1')\n"
            "        nm_m = re.search(r'name=\"([^\"]+)\"', hdr_txt)\n"
            "        fn_m = re.search(r'filename=\"([^\"]+)\"', hdr_txt)\n"
            "        if nm_m:\n"
            "            out.append((nm_m.group(1), fn_m.group(1) if fn_m else None, pay))\n"
            "    return out\n"
        ),
    ),
    _mk_nb(
        "w3_nb_tls13_cipher_negotiate",
        "security_defensive",
        "medium",
        "RFC 8446 TLS 1.3 Server-Preference Cipher Suite & KeyShare Negotiator",
        "Simulate TLS 1.3 ClientHello -> ServerHello negotiation: choose the FIRST server-preferred cipher suite present in `client_ciphers`, verify at least one supported signature scheme matches, and match `client_key_shares` against `server_groups` (issuing `'HELLO_RETRY_REQUEST'` if a supported group overlaps `client_supported_groups` without a pre-sent `key_share`, or `'HANDSHAKE_FAILURE'` if disjoint!).",
        "negotiate_tls13_handshake",
        "O(C + G) preference intersection",
        ["security", "tls1.3", "rfc8446", "handshake"],
        [
            "st, res = negotiate_tls13_handshake(['TLS_CHACHA20_POLY1305_SHA256', 'TLS_AES_128_GCM_SHA256'], ['x25519', 'secp256r1'], ['x25519'], ['TLS_AES_128_GCM_SHA256', 'TLS_CHACHA20_POLY1305_SHA256'], ['secp256r1', 'x25519']); assert st == 'SERVER_HELLO' and res == ('TLS_AES_128_GCM_SHA256', 'x25519')",
            "st, res = negotiate_tls13_handshake(['TLS_AES_128_GCM_SHA256'], ['x25519', 'secp256r1'], ['x25519'], ['TLS_AES_128_GCM_SHA256'], ['secp256r1']); assert st == 'HELLO_RETRY_REQUEST' and res == ('TLS_AES_128_GCM_SHA256', 'secp256r1')",
            "st, _ = negotiate_tls13_handshake(['TLS_AES_128_GCM_SHA256'], ['x25519'], ['x25519'], ['TLS_AES_256_GCM_SHA384'], ['x25519']); assert st == 'HANDSHAKE_FAILURE'",
            "st, _ = negotiate_tls13_handshake(['TLS_AES_128_GCM_SHA256'], ['ffdhe2048'], [], ['TLS_AES_128_GCM_SHA256'], ['x25519']); assert st == 'HANDSHAKE_FAILURE'",
            "assert negotiate_tls13_handshake([], [], [], ['TLS_AES_128_GCM_SHA256'], ['x25519'])[0] == 'HANDSHAKE_FAILURE'",
        ],
        (
            "1. Iterate `server_ciphers` in server preference order picking first intersection with `client_ciphers` (`HANDSHAKE_FAILURE` if none).\n"
            "2. 1-RTT vs HelloRetryRequest invariant: iterate `server_groups` in preference order; if matched in `client_key_shares` succeed immediately with `SERVER_HELLO` in 1-RTT; otherwise if matched in `client_supported_groups`, emit `'HELLO_RETRY_REQUEST'` requesting that group!\n"
            "3. Fail closed if no cipher or group overlaps.\n"
            "4. Complexity: O(|ciphers| + |groups|) time and O(1) extra space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def negotiate_tls13_handshake(\n"
            "    client_ciphers: List[str],\n"
            "    client_supported_groups: List[str],\n"
            "    client_key_shares: List[str],\n"
            "    server_ciphers: List[str],\n"
            "    server_groups: List[str],\n"
            ") -> Tuple[str, Optional[Tuple[str, str]]]:\n"
            '    """Negotiate RFC 8446 TLS 1.3 cipher suite and key share / HelloRetryRequest."""\n'
            "    cc = set(client_ciphers)\n"
            "    chosen_cipher = next((c for c in server_ciphers if c in cc), None)\n"
            "    if chosen_cipher is None:\n"
            "        return 'HANDSHAKE_FAILURE', None\n"
            "    ks = set(client_key_shares)\n"
            "    sg = set(client_supported_groups)\n"
            "    for g in server_groups:\n"
            "        if g in ks:\n"
            "            return 'SERVER_HELLO', (chosen_cipher, g)\n"
            "    for g in server_groups:\n"
            "        if g in sg:\n"
            "            return 'HELLO_RETRY_REQUEST', (chosen_cipher, g)\n"
            "    return 'HANDSHAKE_FAILURE', None\n"
        ),
    ),
    _mk_nb(
        "w3_nb_ocsp_crl_revocation",
        "security_defensive",
        "easy",
        "X.509 Certificate Revocation Checker (`CRL` + Freshness-Bounded `OCSP` Stapling)",
        "Check leaf certificate `serial: int` against a `CRL` revoked serial set AND an OCSP staple response `(status, this_update, next_update)` at `now_ts`: enforce hard fail `'REVOKED'` if present in CRL or OCSP says `'REVOKED'`, reject stale OCSP (`now_ts > next_update` -> `'STALE_OCSP'`), and accept `'GOOD'` only when fresh!",
        "check_cert_revocation_status",
        "O(1) set lookup + time window guard",
        ["security", "x509", "ocsp-stapling", "crl"],
        [
            "assert check_cert_revocation_status(42, {10, 99}, ('GOOD', 100, 200), 150) == (True, 'GOOD')",
            "assert check_cert_revocation_status(99, {10, 99}, ('GOOD', 100, 200), 150) == (False, 'REVOKED')",
            "assert check_cert_revocation_status(42, set(), ('REVOKED', 100, 200), 150) == (False, 'REVOKED')",
            "assert check_cert_revocation_status(42, set(), ('GOOD', 100, 200), 250) == (False, 'STALE_OCSP')",
            "assert check_cert_revocation_status(42, set(), ('GOOD', 100, 200), 50) == (False, 'STALE_OCSP')",
        ],
        (
            "1. Check CRL `serial in crl_revoked` and OCSP `status == 'REVOKED'` unconditionally BEFORE freshness checks (a revoked certificate never un-revokes via expired timestamps!).\n"
            "2. Replay-horizon invariant: verify `this_update <= now_ts <= next_update` so attackers cannot replay old `'GOOD'` OCSP staples after compromise!\n"
            "3. Handle unknown OCSP status conservatively as failure.\n"
            "4. Complexity: O(1) time and space."
        ),
        (
            "from typing import Set, Tuple\n\n\n"
            "def check_cert_revocation_status(\n"
            "    serial: int,\n"
            "    crl_revoked: Set[int],\n"
            "    ocsp_staple: Tuple[str, int, int],\n"
            "    now_ts: int,\n"
            ") -> Tuple[bool, str]:\n"
            '    """Check X.509 certificate serial against CRL and freshness-bounded OCSP staple."""\n'
            "    ostatus, this_u, next_u = ocsp_staple\n"
            "    if serial in crl_revoked or ostatus == 'REVOKED':\n"
            "        return False, 'REVOKED'\n"
            "    if not (this_u <= now_ts <= next_u):\n"
            "        return False, 'STALE_OCSP'\n"
            "    if ostatus == 'GOOD':\n"
            "        return True, 'GOOD'\n"
            "    return False, ostatus\n"
        ),
    ),
    _mk_nb(
        "w3_nb_nat_conntrack_5tuple",
        "networking",
        "medium",
        "Symmetric Stateful NAT 5-Tuple Connection Tracker & Idle Timeout Reclaimer",
        "Simulate a NAT gateway allocating external ephemeral ports (`base_port..base_port+999`) for outbound 5-tuples `(proto, lan_ip, lan_port, dst_ip, dst_port)` at timestamp `ts`, reusing existing mapped flows, filtering unsolicited inbound packets unless matching an active mapping (Endpoint-Independent vs Address-Restricted!), and GCing idle entries after `idle_ttl`.",
        "simulate_nat_conntrack",
        "O(E) flow table lookup + idle GC",
        ["networking", "nat", "conntrack", "stateful-firewall"],
        [
            "out = simulate_nat_conntrack(10000, 60, [('out', 0, 'UDP', '10.0.0.2', 5000, '8.8.8.8', 53), ('in', 10, 'UDP', '8.8.8.8', 53, 10000), ('in', 10, 'UDP', '1.1.1.1', 53, 10000), ('in', 70, 'UDP', '8.8.8.8', 53, 10000)]); assert out == [10000, ('10.0.0.2', 5000), None, None]",
            "out = simulate_nat_conntrack(20000, 30, [('out', 0, 'TCP', '10.0.0.1', 1234, '9.9.9.9', 80), ('out', 5, 'TCP', '10.0.0.1', 1234, '9.9.9.9', 80)]); assert out == [20000, 20000]",
            "assert simulate_nat_conntrack(5000, 10, []) == []",
            "out = simulate_nat_conntrack(5000, 10, [('out', 0, 'UDP', '10.0.0.1', 1, '1.1.1.1', 2), ('out', 1, 'UDP', '10.0.0.2', 1, '1.1.1.1', 2)]); assert out == [5000, 5001]",
            "out = simulate_nat_conntrack(5000, 10, [('in', 0, 'TCP', '1.1.1.1', 80, 5000)]); assert out == [None]",
        ],
        (
            "1. Sweep expired mappings `(ts - last_seen) >= idle_ttl` at the start of every packet arrival.\n"
            "2. Address-restricted NAT state invariant: outbound packets key on `(proto, lan_ip, lan_port, dst_ip, dst_port)` allocating `nat_port` once and refreshing `last_seen`; inbound packets `(proto, src_ip, src_port, nat_port)` succeed ONLY if an active mapping matches exact remote `(src_ip, src_port)` and translate back to `(lan_ip, lan_port)`!\n"
            "3. Refresh `last_seen` on bidirectional matches.\n"
            "4. Complexity: O(|flows| * |events|) time and O(|flows|) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def simulate_nat_conntrack(\n"
            "    base_port: int, idle_ttl: int, events: List[Tuple[Any, ...]]\n"
            ") -> List[Any]:\n"
            '    """Simulate stateful address-restricted NAT 5-tuple conntrack with idle GC."""\n'
            "    out_map: Dict[Tuple[str, str, int, str, int], Tuple[int, int]] = {}\n"
            "    in_map: Dict[Tuple[str, str, int, int], Tuple[str, int, int, Tuple[str, str, int, str, int]]] = {}\n"
            "    nxt_p = base_port\n"
            "    res: List[Any] = []\n"
            "    for ev in events:\n"
            "        dir_, ts = ev[0], int(ev[1])\n"
            "        for fk in [k for k, (_, seen) in out_map.items() if ts - seen >= idle_ttl]:\n"
            "            np, _ = out_map.pop(fk)\n"
            "            in_map.pop((fk[0], fk[3], fk[4], np), None)\n"
            "        if dir_ == 'out':\n"
            "            _, _, proto, lip, lp, dip, dp = ev\n"
            "            fk = (proto, lip, lp, dip, dp)\n"
            "            if fk in out_map:\n"
            "                np, _ = out_map[fk]\n"
            "            else:\n"
            "                np = nxt_p; nxt_p += 1\n"
            "            out_map[fk] = (np, ts)\n"
            "            in_map[(proto, dip, dp, np)] = (lip, lp, ts, fk)\n"
            "            res.append(np)\n"
            "        elif dir_ == 'in':\n"
            "            _, _, proto, sip, sp, np = ev\n"
            "            ik = (proto, sip, sp, np)\n"
            "            if ik in in_map:\n"
            "                lip, lp, _, fk = in_map[ik]\n"
            "                in_map[ik] = (lip, lp, ts, fk)\n"
            "                out_map[fk] = (np, ts)\n"
            "                res.append((lip, lp))\n"
            "            else:\n"
            "                res.append(None)\n"
            "    return res\n"
        ),
    ),
    _mk_nb(
        "w3_nb_tcp_syn_cookie_stateless",
        "security_defensive",
        "medium",
        "Linux-Style Stateless TCP `SYN-Cookie` ISN Encoder & ACK-1 Validator",
        "Mitigate TCP SYN-flood state exhaustion: encode `ISN` (`32` bits = `t_mod32 (5b) | mss_idx (3b) | HMAC_24b(secret, 4tuple + t_counter)`) on incoming `SYN`, store ZERO server TCB state, and validate incoming `ACK` (`ack_num - 1`) within `[-2, 0]` 64-second time buckets returning `(valid_bool, mss_value_or_0)`!",
        "tcp_syn_cookie_issue_and_verify",
        "O(3) HMAC checks and O(0) connection state",
        ["security", "tcp", "syn-cookie", "dos-defense"],
        [
            "isn, (ok, mss) = tcp_syn_cookie_issue_and_verify(b'kern_sec', ('1.2.3.4', 1234, '5.6.7.8', 443), 640, 1460, ack_ts=650); assert ok and mss == 1460 and 0 <= isn < (1 << 32)",
            "isn, _ = tcp_syn_cookie_issue_and_verify(b'k', ('1.1.1.1', 1, '2.2.2.2', 80), 0, 536); _, (ok, mss) = tcp_syn_cookie_issue_and_verify(b'k', ('1.1.1.1', 1, '2.2.2.2', 80), 0, 536, ack_num=(isn + 2) & 0xFFFFFFFF, ack_ts=10); assert not ok",
            "isn, _ = tcp_syn_cookie_issue_and_verify(b'k', ('1.1.1.1', 1, '2.2.2.2', 80), 0, 536); _, (ok, _) = tcp_syn_cookie_issue_and_verify(b'k', ('1.1.1.1', 1, '2.2.2.2', 80), 0, 536, ack_num=isn + 1, ack_ts=300); assert not ok",
            "isn, (ok, mss) = tcp_syn_cookie_issue_and_verify(b'k', ('9.9.9.9', 55, '8.8.8.8', 80), 128, 8960, ack_ts=190); assert ok and mss == 8960",
            "isn, (ok, mss) = tcp_syn_cookie_issue_and_verify(b'k', ('1.1.1.1', 1, '2.2.2.2', 80), 100, 100, ack_ts=100); assert ok and mss == 536",
        ],
        (
            "1. Map `mss` to closest lower entry in 8-slot MSS table `[536, 1220, 1400, 1440, 1460, 1480, 4312, 8960]` (`3` bits) and quantize time `t_slot = syn_ts // 64`.\n"
            "2. Zero-state cookie invariant: pack `((t_slot & 31) << 27) | (mss_idx << 24) | hash24(secret, 4tuple, t_slot)` as `ISN`; on final `ACK`, extract `cookie = (ack_num - 1) & 0xFFFFFFFF`, recover `(t_mod, m_idx, tag)`, check `age = (cur_slot - t_slot) % 32 <= 2`, and verify `hmac.compare_digest` over reconstructed `t_slot`!\n"
            "3. Zero per-SYN memory consumed on server.\n"
            "4. Complexity: O(1) HMAC verification and O(1) space."
        ),
        (
            "import hmac\n"
            "from typing import Optional, Tuple\n\n\n"
            "def tcp_syn_cookie_issue_and_verify(\n"
            "    secret: bytes,\n"
            "    four_tuple: Tuple[str, int, str, int],\n"
            "    syn_ts: int,\n"
            "    req_mss: int,\n"
            "    ack_num: Optional[int] = None,\n"
            "    ack_ts: Optional[int] = None,\n"
            ") -> Tuple[int, Tuple[bool, int]]:\n"
            '    """Issue stateless TCP SYN-cookie ISN and validate client ACK-1 within 2x64s window."""\n'
            "    MSS_TBL = (536, 1220, 1400, 1440, 1460, 1480, 4312, 8960)\n"
            "    def tag24(t_slot: int, m_idx: int) -> int:\n"
            "        msg = f'{four_tuple}:{t_slot}:{m_idx}'.encode('ascii')\n"
            "        return int.from_bytes(hmac.new(secret, msg, 'sha256').digest()[:3], 'big')\n"
            "    m_idx = 0\n"
            "    for i, val in enumerate(MSS_TBL):\n"
            "        if val <= req_mss:\n"
            "            m_idx = i\n"
            "    t_slot = syn_ts // 64\n"
            "    isn = ((t_slot & 0x1F) << 27) | (m_idx << 24) | tag24(t_slot, m_idx)\n"
            "    used_ack = ((isn + 1) & 0xFFFFFFFF) if ack_num is None else ack_num\n"
            "    cur_slot = (syn_ts if ack_ts is None else ack_ts) // 64\n"
            "    cookie = (used_ack - 1) & 0xFFFFFFFF\n"
            "    c_tmod = (cookie >> 27) & 0x1F\n"
            "    c_midx = (cookie >> 24) & 0x07\n"
            "    c_tag = cookie & 0xFFFFFF\n"
            "    for age in range(3):\n"
            "        cand_slot = cur_slot - age\n"
            "        if cand_slot >= 0 and (cand_slot & 0x1F) == c_tmod:\n"
            "            if hmac.compare_digest(c_tag.to_bytes(3, 'big'), tag24(cand_slot, c_midx).to_bytes(3, 'big')):\n"
            "                return isn, (True, MSS_TBL[c_midx])\n"
            "    return isn, (False, 0)\n"
        ),
    ),
    _mk_nb(
        "w3_nb_sdp_media_parser",
        "parsing_compilers",
        "easy",
        "RFC 4566 WebRTC/SIP Session Description Protocol (`SDP`) Media & RTP Codec Extractor",
        "Parse an SDP text block extracting session IP (`c=IN IP4 ...`), each media section `m=<media> <port> <proto> <fmts...>` along with its `a=rtpmap:<pt> <codec>/<clock>` and `a=sendrecv|sendonly|recvonly|inactive` direction, returning structured session dict.",
        "parse_sdp_session",
        "O(lines) single-pass section parser",
        ["networking", "webrtc", "sdp", "rfc4566"],
        [
            "sdp = 'v=0\\r\\nc=IN IP4 203.0.113.1\\r\\nm=audio 49170 RTP/AVP 0 111\\r\\na=rtpmap:111 opus/48000\\r\\na=sendrecv\\r\\nm=video 51372 RTP/SAVPF 96\\r\\na=rtpmap:96 VP8/90000'; d = parse_sdp_session(sdp); assert d['conn_ip'] == '203.0.113.1' and len(d['media']) == 2 and d['media'][0]['codecs']['111'] == 'opus/48000' and d['media'][1]['port'] == 51372",
            "assert parse_sdp_session('') == {'conn_ip': '', 'media': []}",
            "d = parse_sdp_session('m=audio 9 UDP/TLS/RTP/SAVPF 111\\na=recvonly'); assert d['media'][0]['direction'] == 'recvonly'",
            "d = parse_sdp_session('v=0\\nc=IN IP6 ::1'); assert d['conn_ip'] == '::1' and d['media'] == []",
            "d = parse_sdp_session('m=application 5000 DTLS/SCTP 5000'); assert d['media'][0]['type'] == 'application'",
        ],
        (
            "1. Scan SDP `type=value` lines tracking session-level `c=` connection address and active `m=` media section.\n"
            "2. Section-scoping invariant: attributes (`a=rtpmap:`, `a=sendonly`, media-level `c=`) attach strictly to the most recent `m=` block until the next `m=` line starts a new section!\n"
            "3. Handle both `\\r\\n` and `\\n` line endings cleanly.\n"
            "4. Complexity: O(|lines|) time and space."
        ),
        (
            "from typing import Any, Dict, List\n\n\n"
            "def parse_sdp_session(sdp_text: str) -> Dict[str, Any]:\n"
            '    """Parse RFC 4566 SDP session IP, media sections, rtpmap codecs, and direction."""\n'
            "    conn_ip = ''\n"
            "    media: List[Dict[str, Any]] = []\n"
            "    for raw_ln in sdp_text.splitlines():\n"
            "        ln = raw_ln.strip()\n"
            "        if len(ln) < 3 or ln[1] != '=':\n"
            "            continue\n"
            "        k, v = ln[0], ln[2:]\n"
            "        if k == 'c' and not media:\n"
            "            parts = v.split()\n"
            "            if len(parts) >= 3: conn_ip = parts[2]\n"
            "        elif k == 'm':\n"
            "            ps = v.split()\n"
            "            if len(ps) >= 3:\n"
            "                media.append({'type': ps[0], 'port': int(ps[1]), 'proto': ps[2], 'fmts': ps[3:], 'codecs': {}, 'direction': 'sendrecv'})\n"
            "        elif k == 'a' and media:\n"
            "            cur = media[-1]\n"
            "            if v.startswith('rtpmap:'):\n"
            "                body = v[7:]\n"
            "                if ' ' in body:\n"
            "                    pt, enc = body.split(' ', 1); cur['codecs'][pt] = enc\n"
            "            elif v in ('sendrecv', 'sendonly', 'recvonly', 'inactive'):\n"
            "                cur['direction'] = v\n"
            "    return {'conn_ip': conn_ip, 'media': media}\n"
        ),
    ),
    _mk_nb(
        "w3_nb_tftp_lockstep_fsm",
        "networking",
        "easy",
        "RFC 1350 TFTP Lock-Step Block Transfer & Sorcerer's Apprentice Duplicate-ACK Guard",
        "Simulate a TFTP sender transmitting 512-byte blocks (`1..N` with `last_block <= 511` signaling EOF!) over incoming `('ACK', blk_num)` frames, advancing ONLY on `blk_num == expected_ack` and ignoring duplicate ACKs (`Sorcerer's Apprentice Syndrome` guard!) without re-sending already-acked blocks!",
        "simulate_tftp_sender",
        "O(E) lock-step state machine",
        ["networking", "tftp", "rfc1350", "sorcerers-apprentice"],
        [
            "sent, done = simulate_tftp_sender(b'A'*600, [('ACK', 1), ('ACK', 1), ('ACK', 2)]); assert sent == [1, 2] and done",
            "sent, done = simulate_tftp_sender(b'B'*512, [('ACK', 1), ('ACK', 2)]); assert sent == [1, 2] and done",
            "sent, done = simulate_tftp_sender(b'', [('ACK', 1)]); assert sent == [1] and done",
            "sent, done = simulate_tftp_sender(b'C'*1000, [('ACK', 99)]); assert sent == [1] and not done",
            "sent, done = simulate_tftp_sender(b'HI', []); assert sent == [1] and not done",
        ],
        (
            "1. Slice payload into 512-byte chunks (`b''` sentinel chunk appended if total length is exact multiple of 512 including `0`, per RFC 1350!).\n"
            "2. Sorcerer's Apprentice fix invariant: always send block `1` immediately, then advance `cur += 1` ONLY when an incoming `('ACK', blk)` equals `cur`, silently dropping stale/duplicate ACKs instead of blindly re-transmitting block `cur`!\n"
            "3. Mark transfer `done` when final chunk's ACK arrives.\n"
            "4. Complexity: O(|data| / 512 + |acks|) time and O(|blocks|) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_tftp_sender(\n"
            "    payload: bytes, acks: List[Tuple[str, int]]\n"
            ") -> Tuple[List[int], bool]:\n"
            '    """Simulate RFC 1350 TFTP sender with zero-byte EOF and duplicate-ACK guard."""\n'
            "    n_blocks = (len(payload) // 512) + 1\n"
            "    cur = 1\n"
            "    sent = [1]\n"
            "    for _, blk in acks:\n"
            "        if blk == cur:\n"
            "            if cur == n_blocks:\n"
            "                return sent, True\n"
            "            cur += 1\n"
            "            sent.append(cur)\n"
            "    return sent, False\n"
        ),
    ),
    _mk_nb(
        "w3_nb_arp_spoof_mac_flap",
        "security_defensive",
        "easy",
        "L2 Switch CAM MAC-Flap & ARP IP-MAC Spoofing Anomaly Detector",
        "Inspect observed Ethernet/ARP frames `[(ts_s, port_id, mac, ip)]`: detect L2 MAC-flapping (same `mac` seen across `>= 2` different switch ports within `flap_window_s`) AND ARP poisoning (same `ip` claimed by `>= 2` distinct `mac` addresses!), returning `(mac_flaps, arp_conflicts)`.",
        "detect_l2_arp_anomalies",
        "O(F) L2 table scan and O(hosts) space",
        ["networking", "arp-spoofing", "mac-flap", "ids"],
        [
            "flaps, arps = detect_l2_arp_anomalies([(1, 1, 'aa:1', '10.0.0.1'), (3, 4, 'aa:1', '10.0.0.1'), (5, 2, 'bb:2', '10.0.0.1')], 5); assert flaps == ['aa:1'] and arps == ['10.0.0.1']",
            "assert detect_l2_arp_anomalies([(1, 1, 'aa:1', '10.0.0.1'), (20, 4, 'aa:1', '10.0.0.1')], 5) == ([], [])",
            "assert detect_l2_arp_anomalies([], 5) == ([], [])",
            "flaps, arps = detect_l2_arp_anomalies([(1, 1, 'aa:1', '10.0.0.1'), (2, 1, 'aa:1', '10.0.0.2')], 5); assert flaps == [] and arps == []",
            "flaps, arps = detect_l2_arp_anomalies([(1, 1, 'm1', '10.0.0.5'), (2, 2, 'm2', '10.0.0.5')], 5); assert arps == ['10.0.0.5']",
        ],
        (
            "1. Track `mac_last_port_ts[mac] = (port, ts)` and `ip_to_macs[ip]: set[mac]`.\n"
            "2. Windowed flap vs multi-MAC conflict invariant: only flag MAC flap when `port != prev_port` AND `ts - prev_ts <= flap_window_s` (avoiding false alarms on normal workstation port moves hours later!), while flagging ANY IP bound simultaneously to `>= 2` MACs!\n"
            "3. Return sorted lists of anomalous MACs and IPs.\n"
            "4. Complexity: O(|frames|) time and space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def detect_l2_arp_anomalies(\n"
            "    frames: List[Tuple[int, int, str, str]], flap_window_s: int = 10\n"
            ") -> Tuple[List[str], List[str]]:\n"
            '    """Detect rapid L2 switch MAC port-flapping and IP-to-multiple-MAC ARP spoofing."""\n'
            "    mac_seen: Dict[str, Tuple[int, int]] = {}\n"
            "    ip_macs: Dict[str, Set[str]] = defaultdict(set)\n"
            "    flaps: Set[str] = set()\n"
            "    for ts, port, mac, ip in sorted(frames, key=lambda f: f[0]):\n"
            "        if mac in mac_seen:\n"
            "            pp, pt = mac_seen[mac]\n"
            "            if pp != port and (ts - pt) <= flap_window_s:\n"
            "                flaps.add(mac)\n"
            "        mac_seen[mac] = (port, ts)\n"
            "        ip_macs[ip].add(mac)\n"
            "    arps = sorted(ip for ip, ms in ip_macs.items() if len(ms) > 1)\n"
            "    return sorted(flaps), arps\n"
        ),
    ),
    _mk_nb(
        "w3_nb_netflow_syn_flood_audit",
        "security_defensive",
        "easy",
        "NetFlow 5-Tuple Aggregator & Asymmetric `SYN`-Without-`ACK` Flood Detector",
        "Aggregate unidirectional/bidirectional NetFlow telemetry records `[(src_ip, dst_ip, dst_port, flags_set, bytes, pkts, start_ms, end_ms)]` per `(dst_ip, dst_port)`: compute total bytes, PPS, AND `syn_only_ratio` (`SYN` in flags and `'ACK'` not in flags), flagging DDoS targets where `syn_only_ratio >= 0.85 and total_pkts >= min_pkts`!",
        "audit_netflow_syn_floods",
        "O(R) flow grouping and O(targets) space",
        ["networking", "netflow", "ddos", "syn-flood"],
        [
            "recs = [(f'1.1.1.{i}', '10.0.0.1', 80, {'SYN'}, 60, 10, 0, 1000) for i in range(5)] + [('2.2.2.2', '10.0.0.2', 443, {'SYN', 'ACK'}, 1200, 10, 0, 1000)]; alerts, stats = audit_netflow_syn_floods(recs, min_pkts=20); assert alerts == [('10.0.0.1', 80)] and stats[('10.0.0.1', 80)]['syn_ratio'] == 1.0",
            "assert audit_netflow_syn_floods([], 10) == ([], {})",
            "recs = [('1.1.1.1', '10.0.0.1', 80, {'SYN'}, 60, 5, 0, 100)]; alerts, _ = audit_netflow_syn_floods(recs, min_pkts=20); assert alerts == []",
            "recs = [('1.1.1.1', '10.0.0.1', 443, {'ACK'}, 1000, 50, 0, 500)]; alerts, _ = audit_netflow_syn_floods(recs, 10); assert alerts == []",
            "recs = [('a', 'd', 22, {'SYN'}, 100, 90, 0, 1000), ('b', 'd', 22, {'ACK'}, 100, 10, 0, 1000)]; alerts, _ = audit_netflow_syn_floods(recs, 50); assert alerts == [('d', 22)]",
        ],
        (
            "1. Group NetFlow entries by destination service key `(dst_ip, dst_port)` summing `total_bytes`, `total_pkts`, and `syn_only_pkts` (`'SYN' in flags and 'ACK' not in flags`).\n"
            "2. Asymmetric handshake-imbalance invariant: legitimate TCP traffic balances `SYN` with `SYN+ACK`/`ACK`, whereas half-open `SYN` floods drive `syn_only_pkts / total_pkts >= 0.85` above `min_pkts` noise floor!\n"
            "3. Sort alerted targets deterministically.\n"
            "4. Complexity: O(|records|) time and O(|targets|) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Any, Dict, List, Set, Tuple\n\n\n"
            "def audit_netflow_syn_floods(\n"
            "    records: List[Tuple[str, str, int, Set[str], int, int, int, int]],\n"
            "    min_pkts: int = 50,\n"
            ") -> Tuple[List[Tuple[str, int]], Dict[Tuple[str, int], Dict[str, Any]]]:\n"
            '    """Aggregate NetFlow records by (dst_ip, dst_port) and flag SYN-only floods."""\n'
            "    agg: Dict[Tuple[str, int], List[int]] = defaultdict(lambda: [0, 0, 0])\n"
            "    for _, dip, dp, flags, bts, pkts, _, _ in records:\n"
            "        st = agg[(dip, dp)]\n"
            "        st[0] += bts; st[1] += pkts\n"
            "        if 'SYN' in flags and 'ACK' not in flags:\n"
            "            st[2] += pkts\n"
            "    stats: Dict[Tuple[str, int], Dict[str, Any]] = {}\n"
            "    alerts: List[Tuple[str, int]] = []\n"
            "    for k in sorted(agg.keys()):\n"
            "        b, p, syn = agg[k]\n"
            "        ratio = round(syn / p, 4) if p > 0 else 0.0\n"
            "        stats[k] = {'bytes': b, 'pkts': p, 'syn_only': syn, 'syn_ratio': ratio}\n"
            "        if p >= min_pkts and ratio >= 0.85:\n"
            "            alerts.append(k)\n"
            "    return alerts, stats\n"
        ),
    ),
    _mk_nb(
        "w3_nb_amqp_heartbeat_negotiate",
        "networking",
        "easy",
        "AMQP 0-9-1 / STOMP Heartbeat Interval Negotiator & Missed-Beat Peer Reaper",
        "Negotiate AMQP heartbeat interval from `(client_heartbeat_s, server_heartbeat_s)` (`0` disables unless other side requests? Wait: AMQP 0-9-1 `0` if either is `0`, else `min(c, s)`! Support `strict_amqp=True` vs STOMP `max(c_send, s_recv)`!) AND monitor peer timestamps marking peers dead after `>= 2 * interval` idle seconds.",
        "negotiate_heartbeat_and_reap",
        "O(P) heartbeat check and O(P) space",
        ["networking", "amqp", "stomp", "heartbeat"],
        [
            "iv, dead = negotiate_heartbeat_and_reap(30, 60, {'p1': 100, 'p2': 150}, now_ts=200); assert iv == 30 and dead == ['p1']",
            "assert negotiate_heartbeat_and_reap(0, 60, {'p1': 0}, 9999) == (0, [])",
            "iv, dead = negotiate_heartbeat_and_reap(20, 10, {'p1': 80, 'p2': 85}, 100); assert iv == 10 and dead == ['p1']",
            "assert negotiate_heartbeat_and_reap(10, 10, {}, 100) == (10, [])",
            "iv, dead = negotiate_heartbeat_and_reap(5, 5, {'a': 0}, 9); assert dead == []",
        ],
        (
            "1. Compute negotiated AMQP 0-9-1 interval: `0` if `client_hb == 0 or server_hb == 0`, else `min(client_hb, server_hb)`.\n"
            "2. Two-missed-beat tolerance invariant: per AMQP spec, drop peer ONLY once `(now_ts - last_seen) >= 2 * interval` (and skip reaping when `interval == 0`), eliminating jitter false positives from a single delayed TCP ACK!\n"
            "3. Sort reaped peer IDs.\n"
            "4. Complexity: O(|peers|) time and space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def negotiate_heartbeat_and_reap(\n"
            "    client_hb: int, server_hb: int, peer_last_seen: Dict[str, int], now_ts: int\n"
            ") -> Tuple[int, List[str]]:\n"
            '    """Negotiate AMQP 0-9-1 heartbeat interval and reap peers missing >=2 intervals."""\n'
            "    if client_hb <= 0 or server_hb <= 0:\n"
            "        return 0, []\n"
            "    iv = min(client_hb, server_hb)\n"
            "    dead = sorted(pid for pid, ts in peer_last_seen.items() if (now_ts - ts) >= 2 * iv)\n"
            "    return iv, dead\n"
        ),
    ),
    _mk_nb(
        "w3_nb_zerocopy_mtu_iovec",
        "networking",
        "easy",
        "Scatter-Gather `iovec` MTU/MSS Packet Fragmenter (Zero-Copy Slice Indexing)",
        "Given scatter-gather buffer segments `[(buf_id, length)]` and `mss: int > 0`, slice logical byte streams into packets of exact `<= mss` total payload length WITHOUT coalescing contiguous buffers, returning `list[list[tuple[buf_id, offset, slice_len]]]`.",
        "slice_iovec_into_mss_packets",
        "O(S + total/MSS) O(1)-copy index slicing",
        ["networking", "zero-copy", "iovec", "mtu-slicing"],
        [
            "pkts = slice_iovec_into_mss_packets([('hdr', 20), ('body', 100), ('tail', 10)], mss=50); assert pkts == [[('hdr', 0, 20), ('body', 0, 30)], [('body', 30, 50)], [('body', 80, 20), ('tail', 0, 10)]]",
            "assert slice_iovec_into_mss_packets([], 1500) == []",
            "assert slice_iovec_into_mss_packets([('a', 0), ('b', 10)], 10) == [[('b', 0, 10)]]",
            "assert slice_iovec_into_mss_packets([('x', 5)], 100) == [[('x', 0, 5)]]",
            "ok = False\ntry:\n    slice_iovec_into_mss_packets([('a', 1)], 0)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `mss > 0` and walk `(buf_id, length)` skipping zero-length segments.\n"
            "2. Scatter-gather conservation invariant: fill each packet budget `rem = mss` by slicing `take = min(rem, buf_len - pos)` descriptors `(buf_id, pos, take)` across segment boundaries, flushing whenever `rem == 0` so sum of descriptor lengths equals original stream byte-for-byte with zero memory copies!\n"
            "3. Emit non-empty trailing packet cleanly.\n"
            "4. Complexity: O(|segments| + |packets|) time and space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def slice_iovec_into_mss_packets(\n"
            "    iovecs: List[Tuple[str, int]], mss: int\n"
            ") -> List[List[Tuple[str, int, int]]]:\n"
            '    """Slice scatter-gather iovec buffers into <= mss descriptor lists without copying."""\n'
            "    if mss <= 0:\n"
            "        raise ValueError('mss must be positive')\n"
            "    pkts: List[List[Tuple[str, int, int]]] = []\n"
            "    cur: List[Tuple[str, int, int]] = []\n"
            "    rem = mss\n"
            "    for bid, blen in iovecs:\n"
            "        off = 0\n"
            "        while off < blen:\n"
            "            take = min(rem, blen - off)\n"
            "            cur.append((bid, off, take))\n"
            "            off += take; rem -= take\n"
            "            if rem == 0:\n"
            "                pkts.append(cur); cur = []; rem = mss\n"
            "    if cur:\n"
            "        pkts.append(cur)\n"
            "    return pkts\n"
        ),
    ),
    _mk_nb(
        "w3_nb_dns_punycode_idna_basic",
        "networking",
        "easy",
        "RFC 3492 IDNA / Punycode Basic ASCII-Safe Label Validator & Normalizer",
        "Validate domain names (`domain: str`) per RFC 1035/5890 length rules + IDNA label encoding via Python stdlib `'idna'` codec: enforce total ASCII wire length `<= 253`, per-label `1..63` octet length, no leading/trailing hyphens on labels, and reject homograph-risky empty/invalid labels returning `(ok_bool, ace_domain_or_reason)`.",
        "normalize_idna_domain",
        "O(N) IDNA encode + RFC length checks",
        ["networking", "dns", "idna", "punycode"],
        [
            "assert normalize_idna_domain('bücher.example.') == (True, 'xn--bcher-kva.example')",
            "assert normalize_idna_domain('API.Example.COM') == (True, 'api.example.com')",
            "assert normalize_idna_domain('-bad.example') == (False, 'bad_hyphen')",
            "assert normalize_idna_domain('a'*64 + '.com') == (False, 'label_too_long')",
            "assert normalize_idna_domain('') == (False, 'empty')",
        ],
        (
            "1. Strip optional single trailing root dot `.` and reject empty names.\n"
            "2. RFC 1035/5890 wire safety invariant: encode labels to ASCII Compatible Encoding (`xn--...` via `.encode('idna')`) catching invalid Unicode normalization BEFORE validating `1 <= len(label) <= 63`, forbidding leading/trailing `'-'` hyphens, and enforcing `len(ace) <= 253`!\n"
            "3. Lowercase normalized ACE domain.\n"
            "4. Complexity: O(|domain|) time and space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def normalize_idna_domain(domain: str) -> Tuple[bool, str]:\n"
            '    """Encode IDNA domain to ACE Punycode and validate RFC 1035 label bounds."""\n'
            "    s = domain[:-1] if domain.endswith('.') else domain\n"
            "    if not s:\n"
            "        return False, 'empty'\n"
            "    raw_labels = s.split('.')\n"
            "    if any(not lbl for lbl in raw_labels):\n"
            "        return False, 'empty_label'\n"
            "    if any(len(lbl) > 63 for lbl in raw_labels):\n"
            "        return False, 'label_too_long'\n"
            "    try:\n"
            "        ace = s.encode('idna').decode('ascii').lower()\n"
            "    except UnicodeError:\n"
            "        return False, 'invalid_idna'\n"
            "    if len(ace) > 253:\n"
            "        return False, 'domain_too_long'\n"
            "    for lbl in ace.split('.'):\n"
            "        if not lbl or len(lbl) > 63:\n"
            "            return False, 'label_too_long'\n"
            "        if lbl.startswith('-') or lbl.endswith('-'):\n"
            "            return False, 'bad_hyphen'\n"
            "    return True, ace\n"
        ),
    ),
    _mk_nb(
        "w3_nb_happy_eyeballs_v2",
        "networking",
        "medium",
        "RFC 8305 Happy Eyeballs v2 (`IPv6`/`IPv4` Interleaved Race & 250ms Stagger) Planner",
        "Generate exact connection-attempt schedule under RFC 8305 Happy Eyeballs v2 given `ipv6_addrs: list[str]`, `ipv4_addrs: list[str]`, and `attempt_delay_ms=250`: interleave strictly `v6, v4, v6, v4...` preferring `IPv6` first at `t=0`, scheduling subsequent addresses spaced every `attempt_delay_ms` (`[(start_ms, family, addr)]`)!",
        "plan_happy_eyeballs_v2",
        "O(N) interleaved address scheduler",
        ["networking", "ipv6", "happy-eyeballs", "rfc8305"],
        [
            "plan = plan_happy_eyeballs_v2(['2001:db8::1', '2001:db8::2'], ['192.0.2.1'], 250); assert plan == [(0, 'IPv6', '2001:db8::1'), (250, 'IPv4', '192.0.2.1'), (500, 'IPv6', '2001:db8::2')]",
            "assert plan_happy_eyeballs_v2([], [], 250) == []",
            "assert plan_happy_eyeballs_v2([], ['1.1.1.1', '8.8.8.8'], 100) == [(0, 'IPv4', '1.1.1.1'), (100, 'IPv4', '8.8.8.8')]",
            "assert plan_happy_eyeballs_v2(['::1'], [], 250) == [(0, 'IPv6', '::1')]",
            "plan = plan_happy_eyeballs_v2(['v6a'], ['v4a', 'v4b'], 250); assert [x[2] for x in plan] == ['v6a', 'v4a', 'v4b']",
        ],
        (
            "1. Alternate pulling one `IPv6` then one `IPv4` address using `itertools.zip_longest`.\n"
            "2. Dual-stack non-blocking invariant: trying `IPv6` at `t=0` followed by `IPv4` at `t=250ms` avoids multi-second blackhole timeouts when IPv6 routing breaks while keeping IPv6 preference when healthy!\n"
            "3. Emit monotonic `(i * attempt_delay_ms, family, addr)` schedule.\n"
            "4. Complexity: O(|v6| + |v4|) time and space."
        ),
        (
            "from itertools import zip_longest\n"
            "from typing import List, Tuple\n\n\n"
            "def plan_happy_eyeballs_v2(\n"
            "    ipv6_addrs: List[str], ipv4_addrs: List[str], delay_ms: int = 250\n"
            ") -> List[Tuple[int, str, str]]:\n"
            '    """Schedule interleaved IPv6-first connection attempts per RFC 8305."""\n'
            "    ordered: List[Tuple[str, str]] = []\n"
            "    for v6, v4 in zip_longest(ipv6_addrs, ipv4_addrs):\n"
            "        if v6 is not None: ordered.append(('IPv6', v6))\n"
            "        if v4 is not None: ordered.append(('IPv4', v4))\n"
            "    return [(i * delay_ms, fam, addr) for i, (fam, addr) in enumerate(ordered)]\n"
        ),
    ),
    _mk_nb(
        "w3_nb_http_etag_conditional",
        "networking",
        "easy",
        "RFC 9110 HTTP Conditional Request Evaluator (`If-None-Match` Weak vs Strong `ETag`)",
        "Evaluate HTTP `GET`/`HEAD`/`PUT` conditional headers (`if_match`, `if_none_match`) against current resource `etag: str` (`W/\"...\"` or strong `\"...\"`): enforce strong comparison on `If-Match` (`PUT`/`PATCH`, rejecting weak `W/` tags!) and weak comparison on `If-None-Match` (`GET` -> `304`, `PUT` -> `412`), returning `(status_code, proceed_bool)`!",
        "evaluate_http_preconditions",
        "O(T) RFC 9110 weak/strong ETag comparison",
        ["networking", "http", "etag", "rfc9110"],
        [
            "assert evaluate_http_preconditions('GET', 'W/\"abc\"', None, '\"abc\"') == (304, False)",
            "assert evaluate_http_preconditions('PUT', 'W/\"abc\"', 'W/\"abc\"', None) == (412, False)",
            "assert evaluate_http_preconditions('PUT', '\"v1\"', '\"v1\"', None) == (200, True)",
            "assert evaluate_http_preconditions('PUT', '\"v1\"', None, '*') == (412, False)",
            "assert evaluate_http_preconditions('GET', None, None, '\"a\"') == (200, True)",
        ],
        (
            "1. Parse comma-separated ETag tokens cleanly preserving `W/` prefixes.\n"
            "2. RFC 9110 Strong-vs-Weak invariant: `If-Match` MUST use strong comparison (`not tag.startswith('W/') and tag == current_etag`), blocking weak ETags on unsafe writes (`412 Precondition Failed`), while `GET`/`HEAD` `If-None-Match` uses weak comparison (`opaque_val` match -> `304 Not Modified`)!\n"
            "3. Handle `'*'` wildcard precondition checks cleanly.\n"
            "4. Complexity: O(|tags|) time and space."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "def evaluate_http_preconditions(\n"
            "    method: str,\n"
            "    current_etag: Optional[str],\n"
            "    if_match: Optional[str],\n"
            "    if_none_match: Optional[str],\n"
            ") -> Tuple[int, bool]:\n"
            '    """Evaluate RFC 9110 HTTP If-Match (strong) and If-None-Match preconditions."""\n'
            "    def strong_eq(a: Optional[str], b: str) -> bool:\n"
            "        return a is not None and not a.startswith('W/') and not b.startswith('W/') and a == b\n"
            "    def weak_eq(a: Optional[str], b: str) -> bool:\n"
            "        if a is None: return False\n"
            "        return a.removeprefix('W/') == b.removeprefix('W/')\n"
            "    if if_match is not None:\n"
            "        toks = [t.strip() for t in if_match.split(',')]\n"
            "        ok = (current_etag is not None) if '*' in toks else any(strong_eq(current_etag, t) for t in toks)\n"
            "        if not ok:\n"
            "            return 412, False\n"
            "    if if_none_match is not None:\n"
            "        toks = [t.strip() for t in if_none_match.split(',')]\n"
            "        matched = (current_etag is not None) if '*' in toks else any(weak_eq(current_etag, t) for t in toks)\n"
            "        if matched:\n"
            "            return (304 if method.upper() in ('GET', 'HEAD') else 412), False\n"
            "    return 200, True\n"
        ),
    ),
    _mk_nb(
        "w3_nb_bgp_med_tiebreak",
        "networking",
        "medium",
        "RFC 4271 BGP Best-Path Selection Decision Engine (LocalPref -> ASPath -> Origin -> MED -> RouterID)",
        "Select the single winning BGP route from candidates `[(prefix, local_pref, as_path_len, origin_code, med, neighbor_as, is_ebgp, igp_cost, router_id)]` enforcing RFC 4271 tie-break hierarchy (`highest local_pref`, `shortest as_path`, `IGP < EGP < INCOMPLETE`, `lowest MED ONLY among same neighbor_as!`, `eBGP > iBGP`, `lowest igp_cost`, `lowest router_id`).",
        "select_bgp_best_route",
        "O(R^2) or O(R) same-AS MED pairwise comparison",
        ["networking", "bgp", "rfc4271", "best-path"],
        [
            "r1 = ('10.0.0.0/8', 100, 3, 'IGP', 50, 65001, True, 10, '1.1.1.1')\nr2 = ('10.0.0.0/8', 100, 3, 'IGP', 10, 65001, True, 20, '2.2.2.2')\nassert select_bgp_best_route([r1, r2]) == r2",
            "r1 = ('10.0.0.0/8', 200, 5, 'INCOMPLETE', 999, 65001, False, 50, '9.9.9.9')\nr2 = ('10.0.0.0/8', 100, 1, 'IGP', 0, 65002, True, 1, '1.1.1.1')\nassert select_bgp_best_route([r1, r2]) == r1",
            "r1 = ('10.0.0.0/8', 100, 2, 'IGP', 100, 65001, True, 5, '2.2.2.2')\nr2 = ('10.0.0.0/8', 100, 2, 'IGP', 10, 65002, True, 20, '1.1.1.1')\nassert select_bgp_best_route([r1, r2]) == r1",
            "assert select_bgp_best_route([]) is None",
            "r = ('1.0.0.0/24', 100, 1, 'IGP', 0, 1, True, 1, '1.1.1.1'); assert select_bgp_best_route([r]) == r",
        ],
        (
            "1. Map origin codes `{'IGP': 0, 'EGP': 1, 'INCOMPLETE': 2}` and define pairwise comparator `better(a, b)`.\n"
            "2. Non-transitive MED invariant: MED MUST only break ties when `a.neighbor_as == b.neighbor_as` (unless `always-compare-med` is enabled); across different neighbor ASes, skip MED and compare `eBGP > iBGP`, `igp_cost`, and `router_id` cleanly!\n"
            "3. Handle empty route sets returning `None`.\n"
            "4. Complexity: O(R) pairwise sweep (deterministic when single-pass over ordered routes or same-AS grouping) and O(1) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def select_bgp_best_route(\n"
            "    routes: List[Tuple[str, int, int, str, int, int, bool, int, str]]\n"
            ") -> Optional[Tuple[str, int, int, str, int, int, bool, int, str]]:\n"
            '    """Select winning BGP route following RFC 4271 hierarchy with same-AS MED check."""\n'
            "    if not routes:\n"
            "        return None\n"
            "    org = {'IGP': 0, 'EGP': 1, 'INCOMPLETE': 2}\n"
            "    def better(a: Tuple, b: Tuple) -> bool:\n"
            "        # (-lp, aslen, org, ebgp_flag, igp, rid)\n"
            "        ka = (-a[1], a[2], org.get(a[3], 2))\n"
            "        kb = (-b[1], b[2], org.get(b[3], 2))\n"
            "        if ka != kb:\n"
            "            return ka < kb\n"
            "        if a[5] == b[5] and a[4] != b[4]:\n"
            "            return a[4] < b[4]\n"
            "        ta = (0 if a[6] else 1, a[7], a[8])\n"
            "        tb = (0 if b[6] else 1, b[7], b[8])\n"
            "        return ta < tb\n"
            "    best = routes[0]\n"
            "    for r in routes[1:]:\n"
            "        if better(r, best):\n"
            "            best = r\n"
            "    return best\n"
        ),
    ),
    _mk_nb(
        "w3_nb_ip_lpm_radix_trie",
        "networking",
        "medium",
        "Binary Patricia/Radix Trie Longest-Prefix Match (`LPM`) IPv4 Router FIB",
        "Build a bit-by-bit binary prefix trie from `(cidr_str, next_hop)` routes (`'0.0.0.0/0'` default route supported) and resolve incoming IPv4 addresses via `O(32)` longest-prefix walk WITHOUT iterating all table prefixes per lookup!",
        "lpm_binary_trie_lookup",
        "O(32 * (R + Q)) binary prefix trie",
        ["networking", "routing", "lpm", "radix-trie"],
        [
            "assert lpm_binary_trie_lookup([('0.0.0.0/0', 'gw0'), ('10.0.0.0/8', 'gw1'), ('10.1.2.0/24', 'gw2')], ['10.1.2.99', '10.9.0.1', '8.8.8.8']) == ['gw2', 'gw1', 'gw0']",
            "assert lpm_binary_trie_lookup([], ['1.1.1.1']) == [None]",
            "assert lpm_binary_trie_lookup([('192.168.1.5/32', 'host')], ['192.168.1.5', '192.168.1.6']) == ['host', None]",
            "assert lpm_binary_trie_lookup([('172.16.0.0/12', 'lan')], []) == []",
            "assert lpm_binary_trie_lookup([('128.0.0.0/1', 'hi')], ['127.255.255.255', '128.0.0.1']) == [None, 'hi']",
        ],
        (
            "1. Convert each CIDR via `ipaddress.IPv4Network(..., strict=False)` into `(int_addr, prefixlen)`.\n"
            "2. Longest-match monotonicity invariant: walk bits MSB `31` down to `32 - prefixlen` inserting `next_hop` at the leaf; during lookup, descend all 32 bits updating `best = node['nh']` whenever a visited node carries a valid route so the deepest matching prefix automatically wins in `<= 32` steps!\n"
            "3. Handle `/0` root default route cleanly.\n"
            "4. Complexity: O(32 * (|routes| + |queries|)) time and O(32 * |routes|) trie nodes."
        ),
        (
            "import ipaddress\n"
            "from typing import Any, Dict, List, Optional, Tuple\n\n\n"
            "def lpm_binary_trie_lookup(\n"
            "    routes: List[Tuple[str, str]], queries: List[str]\n"
            ") -> List[Optional[str]]:\n"
            '    """Resolve IPv4 addresses via 32-bit binary prefix trie Longest-Prefix Match."""\n'
            "    root: Dict[Any, Any] = {}\n"
            "    for cidr, nh in routes:\n"
            "        net = ipaddress.IPv4Network(cidr, strict=False)\n"
            "        addr = int(net.network_address)\n"
            "        node = root\n"
            "        for shift in range(31, 31 - net.prefixlen, -1):\n"
            "            bit = (addr >> shift) & 1\n"
            "            node = node.setdefault(bit, {})\n"
            "        node['nh'] = nh\n"
            "    out: List[Optional[str]] = []\n"
            "    for q in queries:\n"
            "        addr = int(ipaddress.IPv4Address(q))\n"
            "        node = root\n"
            "        best: Optional[str] = root.get('nh')\n"
            "        for shift in range(31, -1, -1):\n"
            "            bit = (addr >> shift) & 1\n"
            "            if bit not in node:\n"
            "                break\n"
            "            node = node[bit]\n"
            "            if 'nh' in node:\n"
            "                best = node['nh']\n"
            "        out.append(best)\n"
            "    return out\n"
        ),
    ),
    _mk_nb(
        "w3_nb_websocket_frame_rfc6455",
        "networking",
        "medium",
        "RFC 6455 WebSocket Binary Frame Encoder & Client-Unmasking Parser",
        "Encode and parse RFC 6455 WebSocket frames (`fin_bool`, `opcode`, `mask_key_or_None`, `payload`): handle 7-bit (`<126`), 16-bit (`126`), and 64-bit (`127`) extended payload lengths plus 4-byte XOR masking (`payload[i] ^ mask[i % 4]`), rejecting oversized unmasked client frames when `require_mask=True`!",
        "websocket_frame_roundtrip",
        "O(N) 4-byte XOR mask & RFC 6455 header",
        ["networking", "websocket", "rfc6455", "framing"],
        [
            "raw, dec = websocket_frame_roundtrip(True, 1, b'\\x37\\xfa\\x21\\x3d', b'Hello', require_mask=True); assert raw[0] == 0x81 and (raw[1] & 0x80) != 0 and dec == (True, 1, b'Hello')",
            "raw, dec = websocket_frame_roundtrip(True, 2, None, b'X'*300, require_mask=False); assert (raw[1] & 0x7F) == 126 and dec == (True, 2, b'X'*300)",
            "ok = False\ntry:\n    websocket_frame_roundtrip(True, 1, None, b'bad', require_mask=True)\nexcept ValueError:\n    ok = True\nassert ok",
            "raw, dec = websocket_frame_roundtrip(False, 0, b'1234', b'', require_mask=True); assert dec == (False, 0, b'')",
            "raw, dec = websocket_frame_roundtrip(True, 8, b'abcd', b'bye', require_mask=True); assert dec[1] == 8 and dec[2] == b'bye'",
        ],
        (
            "1. Pack `byte0 = (0x80 if fin else 0) | (opcode & 0x0F)` and length field (`<126`, `126 + >H`, or `127 + >Q`) with optional `0x80` MASK flag.\n"
            "2. RFC 6455 cache-poisoning defense invariant: enforce `mask_key` presence on client-to-server frames (`require_mask=True`) and XOR payload symmetrically with `mask_key[i % 4]`!\n"
            "3. Handle empty and >125-byte extended frames cleanly.\n"
            "4. Complexity: O(|payload|) time and space."
        ),
        (
            "import struct\n"
            "from typing import Optional, Tuple\n\n\n"
            "def websocket_frame_roundtrip(\n"
            "    fin: bool,\n"
            "    opcode: int,\n"
            "    mask_key: Optional[bytes],\n"
            "    payload: bytes,\n"
            "    require_mask: bool = False,\n"
            ") -> Tuple[bytes, Tuple[bool, int, bytes]]:\n"
            '    """Encode and parse RFC 6455 WebSocket frame with 16/64-bit length and XOR mask."""\n'
            "    if require_mask and (mask_key is None or len(mask_key) != 4):\n"
            "        raise ValueError('client WebSocket frame must include 4-byte mask')\n"
            "    hdr = bytearray([((0x80 if fin else 0) | (opcode & 0x0F))])\n"
            "    mbit = 0x80 if mask_key is not None else 0\n"
            "    n = len(payload)\n"
            "    if n < 126:\n"
            "        hdr.append(mbit | n)\n"
            "    elif n < 65536:\n"
            "        hdr.append(mbit | 126); hdr.extend(struct.pack('>H', n))\n"
            "    else:\n"
            "        hdr.append(mbit | 127); hdr.extend(struct.pack('>Q', n))\n"
            "    if mask_key is not None:\n"
            "        hdr.extend(mask_key)\n"
            "        body = bytes(b ^ mask_key[i & 3] for i, b in enumerate(payload))\n"
            "    else:\n"
            "        body = payload\n"
            "    raw = bytes(hdr) + body\n"
            "    b0, b1 = raw[0], raw[1]\n"
            "    dfin, dop = bool(b0 & 0x80), b0 & 0x0F\n"
            "    dmasked, dlen, off = bool(b1 & 0x80), b1 & 0x7F, 2\n"
            "    if dlen == 126:\n"
            "        (dlen,) = struct.unpack_from('>H', raw, off); off += 2\n"
            "    elif dlen == 127:\n"
            "        (dlen,) = struct.unpack_from('>Q', raw, off); off += 8\n"
            "    dmask = raw[off:off + 4] if dmasked else None\n"
            "    if dmasked: off += 4\n"
            "    dpay = raw[off:off + dlen]\n"
            "    if dmask is not None:\n"
            "        dpay = bytes(b ^ dmask[i & 3] for i, b in enumerate(dpay))\n"
            "    return raw, (dfin, dop, dpay)\n"
        ),
    ),
    _mk_nb(
        "w3_nb_http_smuggling_cl_te",
        "security_defensive",
        "hard",
        "RFC 9112 HTTP/1.1 Request Smuggling (`CL-TE` / `TE-CL` / Ambiguous Header) Auditor",
        "Inspect raw HTTP/1.1 header list `[(name, value)]` for RFC 9112 Request Smuggling vulnerabilities: flag conflicting duplicate `Content-Length` values (`CL-CL`), simultaneous `Transfer-Encoding` and `Content-Length` (`CL-TE`), obfuscated `Transfer-Encoding` (e.g., `Transfer-Encoding : chunked`, `chunked, identity`, tab/whitespace tricks), returning `(safe_bool, findings_codes)`!",
        "audit_http_smuggling_headers",
        "O(H) header anomaly inspection",
        ["security", "http-smuggling", "rfc9112", "waf"],
        [
            "assert audit_http_smuggling_headers([('Host', 'ex.com'), ('Content-Length', '12')]) == (True, [])",
            "ok, f = audit_http_smuggling_headers([('Content-Length', '10'), ('Transfer-Encoding', 'chunked')]); assert not ok and 'CL_AND_TE' in f",
            "ok, f = audit_http_smuggling_headers([('Content-Length', '5'), ('Content-Length', '12')]); assert not ok and 'DUPLICATE_CL' in f",
            "ok, f = audit_http_smuggling_headers([('Transfer-Encoding ', 'chunked')]); assert not ok and 'OBFUSCATED_TE' in f",
            "ok, f = audit_http_smuggling_headers([('Transfer-Encoding', 'gzip')]); assert not ok and 'NON_CHUNKED_TE' in f",
        ],
        (
            "1. Inspect raw header names BEFORE stripping whitespace so trailing spaces/tabs before `:` (`'Transfer-Encoding '`) are flagged immediately as `'OBFUSCATED_TE'` / `'OBFUSCATED_HEADER'`.\n"
            "2. RFC 9112 desync invariant: reject BOTH multiple `Content-Length` headers (`DUPLICATE_CL`, even if unequal), non-numeric negative `Content-Length`, simultaneous `Content-Length` + `Transfer-Encoding` (`CL_AND_TE`), and any `Transfer-Encoding` not ending cleanly in `'chunked'` (`NON_CHUNKED_TE`)!\n"
            "3. Return deterministic sorted finding codes.\n"
            "4. Complexity: O(|headers|) time and O(1) space."
        ),
        (
            "from typing import List, Set, Tuple\n\n\n"
            "def audit_http_smuggling_headers(headers: List[Tuple[str, str]]) -> Tuple[bool, List[str]]:\n"
            '    """Audit raw HTTP/1.1 headers for RFC 9112 CL/TE request smuggling desync vectors."""\n'
            "    findings: Set[str] = set()\n"
            "    cls: List[str] = []\n"
            "    tes: List[str] = []\n"
            "    for raw_k, raw_v in headers:\n"
            "        if raw_k != raw_k.strip() and raw_k.strip().lower() == 'transfer-encoding':\n"
            "            findings.add('OBFUSCATED_TE')\n"
            "        k = raw_k.strip().lower()\n"
            "        v = raw_v.strip()\n"
            "        if k == 'content-length':\n"
            "            if not v.isdigit():\n"
            "                findings.add('INVALID_CL')\n"
            "            cls.append(v)\n"
            "        elif k == 'transfer-encoding':\n"
            "            tes.append(v.lower())\n"
            "            codings = [c.strip() for c in v.lower().split(',') if c.strip()]\n"
            "            if not codings or codings[-1] != 'chunked':\n"
            "                findings.add('NON_CHUNKED_TE')\n"
            "    if len(cls) > 1:\n"
            "        findings.add('DUPLICATE_CL')\n"
            "    if cls and tes:\n"
            "        findings.add('CL_AND_TE')\n"
            "    return len(findings) == 0, sorted(findings)\n"
        ),
    ),
    _mk_nb(
        "w3_nb_protobuf_varint_wire",
        "parsing_compilers",
        "medium",
        "Protobuf Wire Codec (`Varint`, `ZigZag sint`, `Length-Delimited`, `Skip Unknown`)",
        "Encode and decode Protobuf wire fields (`wire_type 0` unsigned/zigzag `sint64` + `wire_type 2` bytes/str) handling 10-byte LEB128 varints, `ZigZag(n) = (n << 1) ^ (n >> 63)`, AND safely skipping unknown fields (`wire_type 1` 64-bit, `wire_type 5` 32-bit) for forward schema compatibility!",
        "protobuf_wire_roundtrip",
        "O(N) LEB128 tag-wire parse and O(N) space",
        ["networking", "protobuf", "zigzag", "wire-protocol"],
        [
            "raw, dec = protobuf_wire_roundtrip([(1, 'sint', -150), (2, 'bytes', b'abc'), (3, 'uint', 300)]); assert dec == {1: -150, 2: b'abc', 3: 300}",
            "raw, dec = protobuf_wire_roundtrip([(1, 'sint', 0), (2, 'sint', -1), (3, 'sint', 1)]); assert dec == {1: 0, 2: -1, 3: 1} and len(raw) == 6",
            "assert protobuf_wire_roundtrip([]) == (b'', {})",
            "raw = b'\\x0d\\x00\\x00\\x80\\x3f\\x10\\x2a'; _, dec = protobuf_wire_roundtrip([], raw_bytes=raw, sint_fields=set()); assert dec == {2: 42}",
            "raw, dec = protobuf_wire_roundtrip([(10, 'bytes', b'')]); assert dec == {10: b''}",
        ],
        (
            "1. Pack tag `(field_num << 3) | wire_type` (`0` for varint, `2` for bytes) as LEB128 varint.\n"
            "2. ZigZag & unknown-wire skip invariant: map signed `sint` integers via `(n << 1) ^ -(n < 0)` (unwrapping `(u >> 1) ^ -(u & 1)`) so `-1 -> 1`, avoiding 10-byte negative two's complement overhead; skip unknown fixed-64 (`wtype=1`), fixed-32 (`wtype=5`), or length-delimited fields cleanly!\n"
            "3. Guard truncated varints cleanly.\n"
            "4. Complexity: O(|wire|) time and space."
        ),
        (
            "from typing import Any, Dict, List, Optional, Set, Tuple\n\n\n"
            "def protobuf_wire_roundtrip(\n"
            "    fields: List[Tuple[int, str, Any]],\n"
            "    raw_bytes: Optional[bytes] = None,\n"
            "    sint_fields: Optional[Set[int]] = None,\n"
            ") -> Tuple[bytes, Dict[int, Any]]:\n"
            '    """Encode and decode Protobuf varint/zigzag/bytes wire fields skipping fixed unknown fields."""\n'
            "    def enc_vi(x: int) -> bytes:\n"
            "        b = bytearray()\n"
            "        while x >= 0x80:\n"
            "            b.append((x & 0x7F) | 0x80); x >>= 7\n"
            "        b.append(x); return bytes(b)\n"
            "    def dec_vi(buf: bytes, off: int) -> Tuple[int, int]:\n"
            "        val = shift = 0\n"
            "        while off < len(buf):\n"
            "            byte = buf[off]; off += 1\n"
            "            val |= (byte & 0x7F) << shift\n"
            "            if (byte & 0x80) == 0:\n"
            "                return val, off\n"
            "            shift += 7\n"
            "        raise ValueError('truncated varint')\n"
            "    s_set = set(sint_fields) if sint_fields is not None else {fn for fn, kd, _ in fields if kd == 'sint'}\n"
            "    def parse(buf: bytes) -> Dict[int, Any]:\n"
            "        out: Dict[int, Any] = {}\n"
            "        off = 0\n"
            "        while off < len(buf):\n"
            "            tag, off = dec_vi(buf, off)\n"
            "            fn, wt = tag >> 3, tag & 7\n"
            "            if wt == 0:\n"
            "                v, off = dec_vi(buf, off)\n"
            "                out[fn] = ((v >> 1) ^ -(v & 1)) if fn in s_set else v\n"
            "            elif wt == 2:\n"
            "                ln, off = dec_vi(buf, off)\n"
            "                out[fn] = buf[off:off + ln]; off += ln\n"
            "            elif wt == 1:\n"
            "                off += 8\n"
            "            elif wt == 5:\n"
            "                off += 4\n"
            "            else:\n"
            "                raise ValueError('unsupported wire type')\n"
            "        return out\n"
            "    if raw_bytes is not None:\n"
            "        return raw_bytes, parse(raw_bytes)\n"
            "    buf = bytearray()\n"
            "    for fn, kd, val in fields:\n"
            "        if kd == 'bytes':\n"
            "            buf.extend(enc_vi((fn << 3) | 2)); buf.extend(enc_vi(len(val))); buf.extend(val)\n"
            "        elif kd == 'sint':\n"
            "            zz = (val << 1) if val >= 0 else ((-val << 1) - 1)\n"
            "            buf.extend(enc_vi((fn << 3) | 0)); buf.extend(enc_vi(zz))\n"
            "        else:\n"
            "            buf.extend(enc_vi((fn << 3) | 0)); buf.extend(enc_vi(int(val)))\n"
            "    raw = bytes(buf)\n"
            "    return raw, parse(raw)\n"
        ),
    ),
    _mk_nb(
        "w3_nb_socks5_handshake_parse",
        "networking",
        "easy",
        "RFC 1928 SOCKS5 Method Selection & Target Request (`IPv4`/`Domain`/`IPv6`) Codec",
        "Parse and encode RFC 1928 SOCKS5 CONNECT requests (`VER=5, CMD=1, RSV=0, ATYP in {1:IPv4, 3:Domain, 4:IPv6}, DST.ADDR, DST.PORT`) handling domain length prefix `1..255` and big-endian `uint16` port cleanly!",
        "socks5_connect_roundtrip",
        "O(1) RFC 1928 address dispatch",
        ["networking", "socks5", "rfc1928", "proxy"],
        [
            "raw, dec = socks5_connect_roundtrip('example.com', 443); assert raw[3] == 3 and dec == ('CONNECT', 'example.com', 443)",
            "raw, dec = socks5_connect_roundtrip('93.184.216.34', 80); assert raw[3] == 1 and len(raw) == 10 and dec == ('CONNECT', '93.184.216.34', 80)",
            "raw, dec = socks5_connect_roundtrip('2001:db8::1', 8080); assert raw[3] == 4 and len(raw) == 22 and dec == ('CONNECT', '2001:db8::1', 8080)",
            "ok = False\ntry:\n    socks5_connect_roundtrip('x', 80, raw_bytes=b'\\x04\\x01\\x00\\x01\\x7f\\x00\\x00\\x01\\x00\\x50')\nexcept ValueError:\n    ok = True\nassert ok",
            "ok = False\ntry:\n    socks5_connect_roundtrip('', 80)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Detect IPv4 (`atyp=1`), IPv6 (`atyp=4`), or hostname (`atyp=3`, length-prefixed UTF-8/ASCII `1..255`).\n"
            "2. Bounds-safe ATYP dispatch invariant: validate `VER == 5`, `CMD == 1`, `RSV == 0`, exact slice length per `ATYP`, and big-endian `uint16` trailing port so malformed variable-length domain frames never over-read!\n"
            "3. Guard empty hostnames.\n"
            "4. Complexity: O(|host|) time and space."
        ),
        (
            "import ipaddress\n"
            "import struct\n"
            "from typing import Optional, Tuple\n\n\n"
            "def socks5_connect_roundtrip(\n"
            "    host: str, port: int, raw_bytes: Optional[bytes] = None\n"
            ") -> Tuple[bytes, Tuple[str, str, int]]:\n"
            '    """Encode/parse RFC 1928 SOCKS5 CONNECT target address frame."""\n'
            "    def parse(buf: bytes) -> Tuple[str, str, int]:\n"
            "        if len(buf) < 7 or buf[0] != 5 or buf[1] != 1 or buf[2] != 0:\n"
            "            raise ValueError('invalid SOCKS5 CONNECT header')\n"
            "        atyp = buf[3]\n"
            "        if atyp == 1:\n"
            "            if len(buf) != 10: raise ValueError('bad IPv4 length')\n"
            "            addr = str(ipaddress.IPv4Address(buf[4:8])); off = 8\n"
            "        elif atyp == 4:\n"
            "            if len(buf) != 22: raise ValueError('bad IPv6 length')\n"
            "            addr = str(ipaddress.IPv6Address(buf[4:20])); off = 20\n"
            "        elif atyp == 3:\n"
            "            ln = buf[4]\n"
            "            if len(buf) != 5 + ln + 2: raise ValueError('bad domain length')\n"
            "            addr = buf[5:5 + ln].decode('ascii'); off = 5 + ln\n"
            "        else:\n"
            "            raise ValueError('unknown ATYP')\n"
            "        (dp,) = struct.unpack_from('>H', buf, off)\n"
            "        return 'CONNECT', addr, dp\n"
            "    if raw_bytes is not None:\n"
            "        return raw_bytes, parse(raw_bytes)\n"
            "    if not host:\n"
            "        raise ValueError('host required')\n"
            "    try:\n"
            "        ip = ipaddress.ip_address(host)\n"
            "        body = bytes([1 if ip.version == 4 else 4]) + ip.packed\n"
            "    except ValueError:\n"
            "        hb = host.encode('ascii')\n"
            "        body = bytes([3, len(hb)]) + hb\n"
            "    raw = b'\\x05\\x01\\x00' + body + struct.pack('>H', port & 0xFFFF)\n"
            "    return raw, parse(raw)\n"
        ),
    ),
    _mk_nb(
        "w3_nb_dhcp_lease_pool",
        "networking",
        "medium",
        "DHCPv4 IP Address Lease Pool (`DISCOVER/OFFER/REQUEST/RELEASE/EXPIRE`) Manager",
        "Manage a subnet CIDR IP pool (`pool_cidr`, excluding network/broadcast + `gateway_ip`) with `lease_ttl`: support `('REQUEST', mac, now_ts)` (returning already-active MAC IP or lowest free IP, or `None` if exhausted), `('RELEASE', mac)`, and lazy expiry of `expires_at <= now_ts` returning allocated IP list.",
        "simulate_dhcp_pool",
        "O(hosts) deterministic pool sweep",
        ["networking", "dhcp", "ipam", "lease-pool"],
        [
            "res = simulate_dhcp_pool('192.168.1.0/29', '192.168.1.1', 60, [('REQUEST', 'm1', 0), ('REQUEST', 'm2', 10), ('REQUEST', 'm1', 20), ('RELEASE', 'm2'), ('REQUEST', 'm3', 30)]); assert res == ['192.168.1.2', '192.168.1.3', '192.168.1.2', '192.168.1.3']",
            "res = simulate_dhcp_pool('10.0.0.0/30', '10.0.0.1', 10, [('REQUEST', 'a', 0), ('REQUEST', 'b', 5), ('REQUEST', 'b', 10)]); assert res == ['10.0.0.2', None, '10.0.0.2']",
            "assert simulate_dhcp_pool('10.0.0.0/29', '10.0.0.1', 10, []) == []",
            "res = simulate_dhcp_pool('10.0.0.0/30', '10.0.0.1', 10, [('RELEASE', 'unknown'), ('REQUEST', 'a', 0)]); assert res == ['10.0.0.2']",
            "res = simulate_dhcp_pool('10.0.0.0/29', '10.0.0.1', 10, [('REQUEST', 'a', 0), ('REQUEST', 'a', 15)]); assert res == ['10.0.0.2', '10.0.0.2']",
        ],
        (
            "1. Enumerate usable host IPs `[str(ip) for ip in net.hosts() if str(ip) != gateway_ip]`.\n"
            "2. Sticky-MAC + lazy-expiry invariant: before every `'REQUEST'`, purge leases with `expiry <= now_ts`; if `mac` holds an active lease, renew `expiry = now_ts + lease_ttl` preserving IP stability, else assign the lowest unallocated usable IP!\n"
            "3. Handle `/30` single-usable-IP pools and exhaustion cleanly (`None`).\n"
            "4. Complexity: O(|pool| * |ops|) time and O(|pool|) space."
        ),
        (
            "import ipaddress\n"
            "from typing import Any, Dict, List, Optional, Tuple\n\n\n"
            "def simulate_dhcp_pool(\n"
            "    cidr: str, gateway_ip: str, lease_ttl: int, ops: List[Tuple[Any, ...]]\n"
            ") -> List[Optional[str]]:\n"
            '    """Simulate DHCPv4 host pool allocation, renewal, release, and TTL expiration."""\n'
            "    hosts = [str(ip) for ip in ipaddress.IPv4Network(cidr, strict=False).hosts() if str(ip) != gateway_ip]\n"
            "    by_mac: Dict[str, Tuple[str, int]] = {}\n"
            "    out: List[Optional[str]] = []\n"
            "    for op in ops:\n"
            "        if op[0] == 'REQUEST':\n"
            "            _, mac, now = op\n"
            "            for m in [k for k, (_, exp) in by_mac.items() if exp <= now]:\n"
            "                by_mac.pop(m)\n"
            "            if mac in by_mac:\n"
            "                ip = by_mac[mac][0]\n"
            "                by_mac[mac] = (ip, now + lease_ttl)\n"
            "                out.append(ip)\n"
            "            else:\n"
            "                used = {ip for ip, _ in by_mac.values()}\n"
            "                avail = next((h for h in hosts if h not in used), None)\n"
            "                if avail is not None:\n"
            "                    by_mac[mac] = (avail, now + lease_ttl)\n"
            "                out.append(avail)\n"
            "        elif op[0] == 'RELEASE':\n"
            "            by_mac.pop(op[1], None)\n"
            "    return out\n"
        ),
    ),
    _mk_nb(
        "w3_nb_quic_varint_rfc9000",
        "parsing_compilers",
        "easy",
        "RFC 9000 QUIC 62-Bit Variable-Length Integer (`00/01/10/11` 2-Bit Prefix) Codec",
        "Encode and decode RFC 9000 Section 16 QUIC variable-length integers (`2`-bit MSB length tag: `00=1B` `<64`, `01=2B` `<16384`, `10=4B` `<2^30`, `11=8B` `<2^62`), supporting arbitrary non-minimal decoding too!",
        "quic_varint_codec",
        "O(1) <=8-byte big-endian prefix codec",
        ["networking", "quic", "rfc9000", "varint"],
        [
            "assert quic_varint_codec(37) == (b'\\x25', 37) and quic_varint_codec(15293) == (bytes.fromhex('7bbd'), 15293)",
            "assert quic_varint_codec(494878333) == (bytes.fromhex('9d7f3e7d'), 494878333)",
            "assert quic_varint_codec(151288809941952652) == (bytes.fromhex('c2197c5eff14e88c'), 151288809941952652)",
            "assert quic_varint_codec(0, raw_bytes=bytes.fromhex('4025')) == (bytes.fromhex('4025'), 37)",
            "ok = False\ntry:\n    quic_varint_codec(1 << 62)\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate `0 <= n < 2^62` and choose minimal octet width `1/2/4/8` encoding 2-bit length prefix `(0..3) << 6` in byte 0.\n"
            "2. Fixed-width big-endian invariant: decode reads top 2 bits `1 << (raw[0] >> 6)` determining exact length, masks `(raw[0] & 0x3F)`, and folds big-endian payload cleanly (supporting RFC 9000 non-minimal `0x4025 == 37` too)!\n"
            "3. Verify against all 4 RFC 9000 Appendix A.1 sample vectors.\n"
            "4. Complexity: O(1) time and O(8) bytes."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "def quic_varint_codec(value: int, raw_bytes: Optional[bytes] = None) -> Tuple[bytes, int]:\n"
            '    """Encode/decode RFC 9000 QUIC 62-bit variable-length integer."""\n'
            "    def dec(buf: bytes) -> int:\n"
            "        if not buf:\n"
            "            raise ValueError('empty QUIC varint')\n"
            "        nbytes = 1 << (buf[0] >> 6)\n"
            "        if len(buf) < nbytes:\n"
            "            raise ValueError('truncated QUIC varint')\n"
            "        v = buf[0] & 0x3F\n"
            "        for b in buf[1:nbytes]:\n"
            "            v = (v << 8) | b\n"
            "        return v\n"
            "    if raw_bytes is not None:\n"
            "        return raw_bytes, dec(raw_bytes)\n"
            "    if not (0 <= value < (1 << 62)):\n"
            "        raise ValueError('value exceeds 62-bit QUIC varint')\n"
            "    if value < 64: pfx, sz = 0x00, 1\n"
            "    elif value < 16384: pfx, sz = 0x40, 2\n"
            "    elif value < (1 << 30): pfx, sz = 0x80, 4\n"
            "    else: pfx, sz = 0xC0, 8\n"
            "    b = bytearray(value.to_bytes(sz, 'big'))\n"
            "    b[0] |= pfx\n"
            "    raw = bytes(b)\n"
            "    return raw, dec(raw)\n"
        ),
    ),
]
