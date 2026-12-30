"""Curated Frontend Engineering, Accessibility, Parsers & Cross-Platform CLI seeds (62 problems)."""

from __future__ import annotations

from typing import Any


def _mk_fe(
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


FRONTEND_CLI_SEEDS: list[dict[str, Any]] = [
    _mk_fe(
        "fe_css_specificity_tuple",
        "frontend_engineering",
        "CSS Selector Specificity Calculator `(IDs, Classes/Attrs/Pseudo-Class, Elements)`",
        "Given a single CSS selector string (supporting `#id`, `.class`, `[attr]`, `:pseudo-class`, `::pseudo-element`, combinators ` `, `>`, `+`, `~`, `*`, and element names), compute its W3C `(a, b, c)` specificity tuple.",
        "css_specificity",
        [
            "assert css_specificity('#nav > ul.list li.active::before') == (1, 2, 3)",
            "assert css_specificity('div#app[data-open]:hover') == (1, 2, 1)",
            "assert css_specificity('* + *') == (0, 0, 0)",
            "assert css_specificity('a:not(.btn)') == (0, 1, 1)",
        ],
        (
            "1. W3C Selectors specificity assigns `(a, b, c)` ignoring universal `*` and combinators (`>`, `+`, `~`, whitespace).\n"
            "2. Strip `:not(...)` / `:is(...)` wrapper syntax while counting inner simple selectors, split pseudo-elements (`::...` -> `c += 1`) before single-colon pseudo-classes (`:...` -> `b += 1`), and count `#id` (`a += 1`), `.class` & `[...]` (`b += 1`), and tag identifiers (`c += 1`).\n"
            "3. Handle universal selectors and complex attribute/pseudo chains cleanly.\n"
            "4. Complexity: O(L) regex tokenization time and O(L) space."
        ),
        (
            "import re\n"
            "from typing import Tuple\n\n\n"
            "def css_specificity(selector: str) -> Tuple[int, int, int]:\n"
            '    """Compute W3C (a, b, c) specificity tuple for a CSS selector."""\n'
            "    s = re.sub(r':(not|is|where)\\(([^)]*)\\)', lambda m: ' ' + m.group(2) + ' ', selector)\n"
            "    s = re.sub(r'[>+~]', ' ', s)\n"
            "    a = len(re.findall(r'#[A-Za-z_-][A-Za-z0-9_-]*', s))\n"
            "    s_no_id = re.sub(r'#[A-Za-z_-][A-Za-z0-9_-]*', ' ', s)\n"
            "    pe = len(re.findall(r'::[A-Za-z_-][A-Za-z0-9_-]*', s_no_id))\n"
            "    s_no_pe = re.sub(r'::[A-Za-z_-][A-Za-z0-9_-]*', ' ', s_no_id)\n"
            "    attrs = len(re.findall(r'\\[[^\\]]+\\]', s_no_pe))\n"
            "    s_no_attr = re.sub(r'\\[[^\\]]+\\]', ' ', s_no_pe)\n"
            "    classes = len(re.findall(r'\\.[A-Za-z_-][A-Za-z0-9_-]*', s_no_attr))\n"
            "    pclasses = len(re.findall(r':[A-Za-z_-][A-Za-z0-9_-]*(?:\\([^)]*\\))?', s_no_attr))\n"
            "    s_tags = re.sub(r'[.:][A-Za-z_-][A-Za-z0-9_-]*(?:\\([^)]*\\))?', ' ', s_no_attr)\n"
            "    tags = len(re.findall(r'\\b[A-Za-z][A-Za-z0-9-]*\\b', s_tags))\n"
            "    return (a, attrs + classes + pclasses, pe + tags)\n"
        ),
    ),
    _mk_fe(
        "fe_wcag_contrast_ratio_check",
        "frontend_engineering",
        "Accessibility WCAG 2.1 Relative Luminance & AA/AAA Contrast Validator",
        "Given two 6-digit `#RRGGBB` hex colors `fg` and `bg`, compute WCAG 2.1 sRGB linearized relative luminance and contrast ratio `(L1 + 0.05) / (L2 + 0.05)`, returning `(round(ratio, 2), ratio >= 4.5, ratio >= 7.0)` (`(ratio, passes_AA, passes_AAA)`).",
        "wcag_contrast",
        [
            "assert wcag_contrast('#000000', '#ffffff') == (21.0, True, True)",
            "assert wcag_contrast('#777777', '#ffffff') == (4.48, False, False)",
            "assert wcag_contrast('#767676', '#ffffff') == (4.54, True, False)",
            "assert wcag_contrast('#123456', '#123456') == (1.0, False, False)",
        ],
        (
            "1. WCAG 2.1 sRGB gamma expansion: normalize channel `c = val / 255.0`, then apply `c / 12.92` if `c <= 0.04045` (or `0.03928`) else `((c + 0.055) / 1.055) ** 2.4`.\n"
            "2. Relative luminance `L = 0.2126 * R + 0.7152 * G + 0.0722 * B`; contrast ratio equals `(max(L1, L2) + 0.05) / (min(L1, L2) + 0.05)`.\n"
            "3. Evaluate AA (`>= 4.5`) and AAA (`>= 7.0`) normal-text thresholds against exact unrounded ratio before rounding output.\n"
            "4. Complexity: O(1) time and space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def wcag_contrast(fg: str, bg: str) -> Tuple[float, bool, bool]:\n"
            '    """Compute WCAG 2.1 contrast ratio and AA/AAA normal-text compliance."""\n'
            "    def lum(hx: str) -> float:\n"
            "        h = hx.lstrip('#')\n"
            "        chs = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]\n"
            "        lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in chs]\n"
            "        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]\n\n"
            "    l1, l2 = lum(fg), lum(bg)\n"
            "    hi, lo = (l1, l2) if l1 >= l2 else (l2, l1)\n"
            "    ratio = (hi + 0.05) / (lo + 0.05)\n"
            "    return (round(ratio, 2), ratio >= 4.5, ratio >= 7.0)\n"
        ),
    ),
    _mk_fe(
        "fe_html_allowlist_xss_sanitizer",
        "frontend_engineering",
        "DOM Security: Strict Tag/Attribute Allowlist HTML Sanitizer (`html.parser`)",
        "Using `html.parser.HTMLParser`, sanitize untrusted HTML keeping only safe tags `{'p','b','i','code','a','ul','li'}` and safe attributes (`href` ONLY on `<a>` and ONLY starting with `https://`, `http://`, or `/`, stripping `javascript:` and all `on*` handlers, plus dropping `<script>`/`<style>` inner text completely!).",
        "sanitize_html_fragment",
        [
            "assert sanitize_html_fragment('<p onclick=\"alert(1)\">Hi <script>evil()</script><b>ok</b></p>') == '<p>Hi <b>ok</b></p>'",
            "assert sanitize_html_fragment('<a href=\"javascript:alert(1)\">x</a>') == '<a>x</a>'",
            "assert sanitize_html_fragment('<a href=\"https://ok.dev\" title=\"x\">go</a>') == '<a href=\"https://ok.dev\">go</a>'",
            "assert sanitize_html_fragment('') == ''",
        ],
        (
            "1. Subclass `html.parser.HTMLParser` tracking `skip_depth` when inside dangerous raw blocks (`script`, `style`) so executable text children are completely dropped instead of leaked as plain text!\n"
            "2. Escape text nodes (`html.escape(..., quote=False)`) and attribute values (`html.escape(..., quote=True)`), permitting `href` strictly when stripped/lowercased scheme starts with `http://`, `https://`, or `/`.\n"
            "3. Handle void/unclosed tags and empty strings cleanly.\n"
            "4. Complexity: O(N) HTML scan time and O(N) buffer space."
        ),
        (
            "import html\n"
            "from html.parser import HTMLParser\n"
            "from typing import List, Optional, Tuple\n\n\n"
            "def sanitize_html_fragment(raw: str) -> str:\n"
            '    """Sanitize HTML fragment via strict tag/attribute allowlist and scheme check."""\n'
            "    if not raw:\n"
            "        return ''\n"
            "    allowed = {'p', 'b', 'i', 'code', 'a', 'ul', 'li'}\n"
            "    drop_inner = {'script', 'style'}\n\n"
            "    class _San(HTMLParser):\n"
            "        def __init__(self) -> None:\n"
            "            super().__init__(convert_charrefs=True)\n"
            "            self.parts: List[str] = []\n"
            "            self.skip = 0\n\n"
            "        def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:\n"
            "            t = tag.lower()\n"
            "            if t in drop_inner:\n"
            "                self.skip += 1\n"
            "                return\n"
            "            if self.skip or t not in allowed:\n"
            "                return\n"
            "            attr_str = ''\n"
            "            if t == 'a':\n"
            "                for k, v in attrs:\n"
            "                    if k.lower() == 'href' and v:\n"
            "                        low = v.strip().lower()\n"
            "                        if low.startswith(('https://', 'http://', '/')):\n"
            "                            attr_str = f' href=\"{html.escape(v.strip(), quote=True)}\"'\n"
            "                            break\n"
            "            self.parts.append(f'<{t}{attr_str}>')\n\n"
            "        def handle_endtag(self, tag: str) -> None:\n"
            "            t = tag.lower()\n"
            "            if t in drop_inner:\n"
            "                self.skip = max(0, self.skip - 1)\n"
            "                return\n"
            "            if not self.skip and t in allowed:\n"
            "                self.parts.append(f'</{t}>')\n\n"
            "        def handle_data(self, data: str) -> None:\n"
            "            if not self.skip:\n"
            "                self.parts.append(html.escape(data, quote=False))\n\n"
            "    p = _San()\n"
            "    p.feed(raw)\n"
            "    p.close()\n"
            "    return ''.join(p.parts)\n"
        ),
    ),
    _mk_fe(
        "fe_vdom_keyed_list_diff",
        "frontend_engineering",
        "Virtual DOM Keyed List Reconciler (Minimal Move/Insert/Delete Ops)",
        "Given `old_keys: list[str]` and `new_keys: list[str]` of unique keys, compute minimal reconciliation operations: `'REMOVE:<k>'` for removed keys, `'INSERT:<k>'` for newly added keys, plus `'KEEP_ANCHOR:<k>'` for keys preserved in Longest Increasing Subsequence relative order and `'MOVE:<k>'` for remaining shared keys needing DOM reorder!",
        "reconcile_keyed_vdom",
        [
            "res = reconcile_keyed_vdom(['a','b','c'], ['b','a','d']); assert set(res['remove']) == set() or res['remove'] == ['c']",
            "res = reconcile_keyed_vdom(['a','b','c','d'], ['a','c','d','b']); assert res['move'] == ['b'] and res['insert'] == [] and res['remove'] == []",
            "assert reconcile_keyed_vdom([], ['x','y']) == {'insert': ['x','y'], 'remove': [], 'move': []}",
            "assert reconcile_keyed_vdom(['x'], []) == {'insert': [], 'remove': ['x'], 'move': []}",
        ],
        (
            "1. Map `old_keys` to old indices `old_pos` so missing keys yield `remove` and fresh keys yield `insert`.\n"
            "2. Collect `old_pos[k]` along `new_keys` for surviving keys and compute Longest Increasing Subsequence (O(N log N) patience sorting with parent links): keys IN the LIS stay anchored in the DOM with zero DOM moves!\n"
            "3. Only surviving keys NOT in the LIS require `move`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from bisect import bisect_left\n"
            "from typing import Dict, List\n\n\n"
            "def reconcile_keyed_vdom(old_keys: List[str], new_keys: List[str]) -> Dict[str, List[str]]:\n"
            '    """Compute minimal insert/remove/move patches using LIS over keyed VDOM nodes."""\n'
            "    old_pos = {k: i for i, k in enumerate(old_keys)}\n"
            "    new_set = set(new_keys)\n"
            "    removes = [k for k in old_keys if k not in new_set]\n"
            "    inserts = [k for k in new_keys if k not in old_pos]\n"
            "    shared = [k for k in new_keys if k in old_pos]\n"
            "    if not shared:\n"
            "        return {'insert': inserts, 'remove': removes, 'move': []}\n"
            "    seq = [old_pos[k] for k in shared]\n"
            "    tails: List[int] = []\n"
            "    tail_idx: List[int] = []\n"
            "    prev = [-1] * len(seq)\n"
            "    for i, x in enumerate(seq):\n"
            "        p = bisect_left(tails, x)\n"
            "        if p == len(tails):\n"
            "            tails.append(x)\n"
            "            tail_idx.append(i)\n"
            "        else:\n"
            "            tails[p] = x\n"
            "            tail_idx[p] = i\n"
            "        if p > 0:\n"
            "            prev[i] = tail_idx[p - 1]\n"
            "    anchored = set()\n"
            "    cur = tail_idx[-1]\n"
            "    while cur != -1:\n"
            "        anchored.add(shared[cur])\n"
            "        cur = prev[cur]\n"
            "    moves = [k for k in shared if k not in anchored]\n"
            "    return {'insert': inserts, 'remove': removes, 'move': moves}\n"
        ),
    ),
    _mk_fe(
        "fe_redux_time_travel_undo_redo",
        "frontend_engineering",
        "Immutable State Store with Time-Travel Undo/Redo History",
        "Simulate a Redux-like state store starting at `state = 0` over actions: `('inc', n)`, `('set', n)`, `('undo', 0)`, `('redo', 0)`. New state mutations truncate any forward redo stack; `'undo'`/`'redo'` at history boundaries are safe no-ops. Return `(current_state, past_len, future_len)`.",
        "simulate_undo_redo_store",
        [
            "assert simulate_undo_redo_store([('inc',5),('inc',3),('undo',0),('undo',0),('redo',0)]) == (5, 1, 1)",
            "assert simulate_undo_redo_store([('inc',5),('undo',0),('set',9),('redo',0)]) == (9, 1, 0)",
            "assert simulate_undo_redo_store([('undo',0),('redo',0)]) == (0, 0, 0)",
            "assert simulate_undo_redo_store([]) == (0, 0, 0)",
        ],
        (
            "1. History invariant: store `(past_stack, present, future_stack)` where `'undo'` pushes `present` onto `future` and pops `past[-1]`, and `'redo'` reverses that symmetrically.\n"
            "2. Crucial rule: any non-history mutation pushes `present` onto `past` AND clears `future` so branching edits never resurrect stale redos!\n"
            "3. Guard empty stacks on `'undo'`/`'redo'` as clean no-ops.\n"
            "4. Complexity: O(N) time and O(N) history stack space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_undo_redo_store(actions: List[Tuple[str, int]]) -> Tuple[int, int, int]:\n"
            '    """Simulate immutable state store with linear time-travel undo/redo stacks."""\n'
            "    past: List[int] = []\n"
            "    present = 0\n"
            "    future: List[int] = []\n"
            "    for act, val in actions:\n"
            "        if act == 'inc':\n"
            "            past.append(present)\n"
            "            present += val\n"
            "            future.clear()\n"
            "        elif act == 'set':\n"
            "            past.append(present)\n"
            "            present = val\n"
            "            future.clear()\n"
            "        elif act == 'undo' and past:\n"
            "            future.append(present)\n"
            "            present = past.pop()\n"
            "        elif act == 'redo' and future:\n"
            "            past.append(present)\n"
            "            present = future.pop()\n"
            "    return (present, len(past), len(future))\n"
        ),
    ),
    _mk_fe(
        "fe_aria_roving_tabindex_nav",
        "frontend_engineering",
        "WAI-ARIA Roving Tabindex Keyboard Navigation (Skip Disabled Items & Wrap)",
        "Given focusable menu items `items: list[tuple[str, bool]]` `(item_id, enabled)`, starting `current_id: str`, and key sequence `keys: list[str]` (`'ArrowDown'|'ArrowUp'|'Home'|'End'`), move focus wrapping around enabled items (skipping `enabled=False`). Return final focused `item_id` or `None` if zero enabled items exist.",
        "aria_roving_focus",
        [
            "it = [('a',True),('b',False),('c',True),('d',True)]; assert aria_roving_focus(it, 'a', ['ArrowDown']) == 'c'",
            "it = [('a',True),('b',False),('c',True)]; assert aria_roving_focus(it, 'a', ['ArrowUp']) == 'c'",
            "it = [('a',False),('b',True),('c',False)]; assert aria_roving_focus(it, 'b', ['Home','End']) == 'b'",
            "assert aria_roving_focus([('a',False)], 'a', ['ArrowDown']) is None",
        ],
        (
            "1. Pre-filter enabled indices in circular list `enabled_ids = [item for item, ok in items if ok]` so disabled controls never trap focus!\n"
            "2. Map `'Home' -> enabled[0]`, `'End' -> enabled[-1]`, `'ArrowDown' -> (pos + 1) % k`, `'ArrowUp' -> (pos - 1) % k` cleanly in O(1) per keystroke.\n"
            "3. Handle empty menus or all-disabled items returning `None`.\n"
            "4. Complexity: O(N + K) time and O(N) enabled-list space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def aria_roving_focus(\n"
            "    items: List[Tuple[str, bool]],\n"
            "    current_id: str,\n"
            "    keys: List[str],\n"
            ") -> Optional[str]:\n"
            '    """Navigate WAI-ARIA roving tabindex menu skipping disabled items with wrap-around."""\n'
            "    enabled = [iid for iid, ok in items if ok]\n"
            "    if not enabled:\n"
            "        return None\n"
            "    idx = enabled.index(current_id) if current_id in enabled else 0\n"
            "    k = len(enabled)\n"
            "    for key in keys:\n"
            "        if key == 'Home':\n"
            "            idx = 0\n"
            "        elif key == 'End':\n"
            "            idx = k - 1\n"
            "        elif key == 'ArrowDown':\n"
            "            idx = (idx + 1) % k\n"
            "        elif key == 'ArrowUp':\n"
            "            idx = (idx - 1) % k\n"
            "    return enabled[idx]\n"
        ),
    ),
    _mk_fe(
        "fe_fuzzy_command_palette_scorer",
        "frontend_engineering",
        "Command Palette (`Cmd+K`) Fuzzy Subsequence Scorer & Tie-Breaker",
        "Given command labels `commands: list[str]` and query `query: str` (case-insensitive), match commands containing `query` as a subsequence, scoring matches with bonuses for prefix start, word-boundary hits (after space/`/`/`-`/`_`), and consecutive character runs (penalizing gaps), returning sorted matching labels best-first.",
        "fuzzy_palette_rank",
        [
            "cmds = ['Open File', 'Format Document', 'Profile Page']; assert fuzzy_palette_rank(cmds, 'of')[0] == 'Open File'",
            "assert fuzzy_palette_rank(['alpha', 'beta'], 'xyz') == []",
            "assert fuzzy_palette_rank(['b', 'a'], '') == ['a', 'b']",
            "assert fuzzy_palette_rank([], 'a') == []",
        ],
        (
            "1. Empty query returns all commands sorted alphabetically (`sorted(commands)`).\n"
            "2. For non-empty queries, verify subsequence reachability greedily or score candidate positions: reward index `0` (+10), word-boundary starts (`prev in ' /-_'` or camelCase transition, +8), and consecutive matches (+6), minus character spread (`-1` per gap).\n"
            "3. Filter non-matches cleanly and break ties by shorter label then lexicographical order.\n"
            "4. Complexity: O(N * L) time and O(N) output space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def fuzzy_palette_rank(commands: List[str], query: str) -> List[str]:\n"
            '    """Rank command-palette items by subsequence boundary/consecutive fuzzy score."""\n'
            "    q = query.strip().lower()\n"
            "    if not q:\n"
            "        return sorted(commands)\n"
            "    scored: List[Tuple[int, int, str]] = []\n"
            "    for cmd in commands:\n"
            "        cl = cmd.lower()\n"
            "        qi = 0\n"
            "        score = 0\n"
            "        prev_idx: Optional[int] = None\n"
            "        for ci, ch in enumerate(cl):\n"
            "            if qi < len(q) and ch == q[qi]:\n"
            "                score += 2\n"
            "                if ci == 0:\n"
            "                    score += 10\n"
            "                elif cmd[ci - 1] in ' /-_.' or (cmd[ci - 1].islower() and cmd[ci].isupper()):\n"
            "                    score += 8\n"
            "                if prev_idx is not None:\n"
            "                    if ci == prev_idx + 1:\n"
            "                        score += 6\n"
            "                    else:\n"
            "                        score -= (ci - prev_idx - 1)\n"
            "                prev_idx = ci\n"
            "                qi += 1\n"
            "        if qi == len(q):\n"
            "            scored.append((-score, len(cmd), cmd))\n"
            "    scored.sort()\n"
            "    return [c for _s, _l, c in scored]\n"
        ),
    ),
    _mk_fe(
        "fe_url_query_string_codec",
        "frontend_engineering",
        "RFC-3986 Percent-Encoded Query String Parser & Canonical Serializer",
        "Without using `urllib`, implement `canonicalize_query_string(qs: str) -> str` that parses `a=2&b=hello%20world&a=1` (handling leading `'?'`, `'+'` or `'%20'` spaces, empty values `'flag='` or `'flag'`), percent-decodes safely, sorts pairs by `(key, value)`, and re-encodes unreserved chars (`[A-Za-z0-9._~-]`) with uppercase `%XX`.",
        "canonicalize_query_string",
        [
            "assert canonicalize_query_string('?b=hello+world&a=2&a=1') == 'a=1&a=2&b=hello%20world'",
            "assert canonicalize_query_string('flag&x=a%2Fb') == 'flag=&x=a%2Fb'",
            "assert canonicalize_query_string('') == ''",
            "assert canonicalize_query_string('?') == ''",
        ],
        (
            "1. Strip optional leading `'?'`, split on `'&'` ignoring empty segments, and partition each pair on the first `'='` (valueless flags map to `''`).\n"
            "2. Decode `'+'` to `' '` and valid `%XX` UTF-8 byte sequences via `bytes.fromhex` accumulator so multi-byte UTF-8 decodes cleanly without splitting surrogates.\n"
            "3. Sort decoded `(key, val)` pairs and re-encode every byte outside RFC-3986 unreserved `A-Za-z0-9-._~` as uppercase `%XX`.\n"
            "4. Complexity: O(N log N) time on query parameters and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def canonicalize_query_string(qs: str) -> str:\n"
            '    """Parse, sort, and RFC-3986 canonicalize a URL query string without urllib."""\n'
            "    s = qs[1:] if qs.startswith('?') else qs\n"
            "    if not s:\n"
            "        return ''\n"
            "    unreserved = set('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~')\n\n"
            "    def dec(part: str) -> str:\n"
            "        part = part.replace('+', ' ')\n"
            "        buf = bytearray()\n"
            "        i = 0\n"
            "        while i < len(part):\n"
            "            if part[i] == '%' and i + 2 < len(part):\n"
            "                try:\n"
            "                    buf.append(int(part[i + 1:i + 3], 16))\n"
            "                    i += 3\n"
            "                    continue\n"
            "                except ValueError:\n"
            "                    pass\n"
            "            buf.extend(part[i].encode('utf-8'))\n"
            "            i += 1\n"
            "        return buf.decode('utf-8', errors='replace')\n\n"
            "    def enc(text: str) -> str:\n"
            "        out: List[str] = []\n"
            "        for b in text.encode('utf-8'):\n"
            "            ch = chr(b)\n"
            "            out.append(ch if ch in unreserved else f'%{b:02X}')\n"
            "        return ''.join(out)\n\n"
            "    pairs: List[Tuple[str, str]] = []\n"
            "    for seg in s.split('&'):\n"
            "        if not seg:\n"
            "            continue\n"
            "        k, _, v = seg.partition('=')\n"
            "        pairs.append((dec(k), dec(v)))\n"
            "    pairs.sort()\n"
            "    return '&'.join(f'{enc(k)}={enc(v)}' for k, v in pairs)\n"
        ),
    ),
    _mk_fe(
        "fe_css_color_hex_rgb_hsl_convert",
        "frontend_engineering",
        "CSS Design-Token Color Converter (`#rgb`/`#rrggbb`/`rgb(...)` -> Normalized HSL)",
        "Parse CSS color strings in `#rgb`, `#rrggbb`, or `rgb(r, g, b)` format and convert into canonical `(h_deg, s_pct, l_pct)` integers rounded to nearest integer (`0..360`, `0..100`, `0..100`).",
        "css_color_to_hsl",
        [
            "assert css_color_to_hsl('#ff0000') == (0, 100, 50)",
            "assert css_color_to_hsl('#0f0') == (120, 100, 50)",
            "assert css_color_to_hsl('rgb(0, 0, 255)') == (240, 100, 50)",
            "assert css_color_to_hsl('#808080') == (0, 0, 50)",
        ],
        (
            "1. Normalize short `#rgb` (`#0f0` -> `00ff00`), 6-digit `#rrggbb`, and `rgb(r, g, b)` channels clamped to `[0, 255]`.\n"
            "2. Convert `[r, g, b] / 255.0` via `cmax`, `cmin`, `delta = cmax - cmin`: `L = (cmax + cmin) / 2`, saturation `0` if `delta == 0` else `delta / (1 - abs(2*L - 1))`, and piecewise hue mod 6 scaled by `60`.\n"
            "3. Handle achromatic grays (`delta == 0` -> `h=0, s=0`) cleanly.\n"
            "4. Complexity: O(1) arithmetic time and space."
        ),
        (
            "import re\n"
            "from typing import Tuple\n\n\n"
            "def css_color_to_hsl(color: str) -> Tuple[int, int, int]:\n"
            '    """Convert CSS #rgb, #rrggbb, or rgb(r,g,b) string to rounded (H, S, L) tuple."""\n'
            "    s = color.strip().lower()\n"
            "    if s.startswith('#'):\n"
            "        hx = s[1:]\n"
            "        if len(hx) == 3:\n"
            "            hx = ''.join(c * 2 for c in hx)\n"
            "        r, g, b = (int(hx[i:i + 2], 16) / 255.0 for i in (0, 2, 4))\n"
            "    else:\n"
            "        m = re.match(r'^rgb\\(\\s*(\\d+)\\s*,\\s*(\\d+)\\s*,\\s*(\\d+)\\s*\\)$', s)\n"
            "        if not m:\n"
            "            raise ValueError('Invalid CSS color')\n"
            "        r, g, b = (min(255, int(m.group(i))) / 255.0 for i in (1, 2, 3))\n"
            "    cmax, cmin = max(r, g, b), min(r, g, b)\n"
            "    d = cmax - cmin\n"
            "    l = (cmax + cmin) / 2.0\n"
            "    if d == 0.0:\n"
            "        return (0, 0, round(l * 100))\n"
            "    sat = d / (1.0 - abs(2.0 * l - 1.0))\n"
            "    if cmax == r:\n"
            "        h = 60.0 * (((g - b) / d) % 6.0)\n"
            "    elif cmax == g:\n"
            "        h = 60.0 * (((b - r) / d) + 2.0)\n"
            "    else:\n"
            "        h = 60.0 * (((r - g) / d) + 4.0)\n"
            "    return (round(h) % 360, round(sat * 100), round(l * 100))\n"
        ),
    ),
    _mk_fe(
        "fe_css_cascade_token_resolver",
        "frontend_engineering",
        "CSS Custom Property (`var(--token, fallback)`) Cycle-Safe Resolver",
        "Given CSS custom properties `tokens: dict[str, str]` (e.g. `{'--bg': 'var(--surface, #fff)', '--surface': '#000'}`) and an expression string `expr`, recursively expand `var(--name[, fallback])` while detecting circular variable references (raising/returning `'CYCLE'` or returning `None` on cycle/unresolved missing var without fallback).",
        "resolve_css_vars",
        [
            "t = {'--a': 'var(--b)', '--b': '16px'}; assert resolve_css_vars('calc(var(--a) * 2)', t) == 'calc(16px * 2)'",
            "assert resolve_css_vars('var(--missing, #fafafa)', {}) == '#fafafa'",
            "assert resolve_css_vars('var(--a)', {'--a':'var(--b)','--b':'var(--a)'}) is None",
            "assert resolve_css_vars('var(--missing)', {}) is None",
        ],
        (
            "1. Parse `var(--name)` and `var(--name, fallback)` safely (matching innermost `var(...)` first handles nested fallbacks like `var(--x, var(--y, 1px))` cleanly!).\n"
            "2. Maintain active resolution `visiting` stack per variable expansion so mutual cycles (`--a -> --b -> --a`) terminate immediately returning `None`.\n"
            "3. When a variable is absent and provides a fallback, resolve that fallback recursively; otherwise return `None`.\n"
            "4. Complexity: O(|expr| + |tokens|) time and recursion depth space."
        ),
        (
            "import re\n"
            "from typing import Dict, Optional, Set\n\n\n"
            "def resolve_css_vars(expr: str, tokens: Dict[str, str]) -> Optional[str]:\n"
            '    """Expand CSS var(--token, fallback) references with cycle detection."""\n'
            "    pat = re.compile(r'var\\((--[A-Za-z0-9_-]+)(?:\\s*,\\s*([^()]+))?\\)')\n\n"
            "    def expand(s: str, stack: Set[str]) -> Optional[str]:\n"
            "        cur = s\n"
            "        while True:\n"
            "            m = pat.search(cur)\n"
            "            if not m:\n"
            "                return cur\n"
            "            name, fb = m.group(1), m.group(2)\n"
            "            if name in stack:\n"
            "                return None\n"
            "            if name in tokens:\n"
            "                val = expand(tokens[name], stack | {name})\n"
            "            elif fb is not None:\n"
            "                val = expand(fb.strip(), stack)\n"
            "            else:\n"
            "                return None\n"
            "            if val is None:\n"
            "                return None\n"
            "            cur = cur[:m.start()] + val + cur[m.end():]\n\n"
            "    return expand(expr, set())\n"
        ),
    ),
    _mk_fe(
        "fe_markdown_safe_renderer_core",
        "frontend_engineering",
        "Safe Markdown Block & Inline Subset Renderer (XSS-Escaped HTML)",
        "Convert simple Markdown lines (`# H1`..`### H3`, `- list item`, fenced code blocks ```` ``` ````, inline `` `code` `` and `**bold**`) into safe HTML escaping all raw `<`, `>`, `&` characters so raw `<script>` in Markdown becomes escaped `&lt;script&gt;` text.",
        "render_safe_markdown",
        [
            "assert render_safe_markdown('# Title\\nHello **world** and `<x>`') == '<h1>Title</h1>\\n<p>Hello <strong>world</strong> and <code>&lt;x&gt;</code></p>'",
            "assert render_safe_markdown('- one\\n- two') == '<ul><li>one</li><li>two</li></ul>'",
            "assert render_safe_markdown('```\\n<a>\\n```') == '<pre><code>&lt;a&gt;</code></pre>'",
            "assert render_safe_markdown('') == ''",
        ],
        (
            "1. Escape raw HTML BEFORE applying Markdown inline regex substitutions (`**...**`, `` `...` ``) — escaping first prevents raw `<script>` injection inside headings or paragraphs!\n"
            "2. Protect inline backtick code spans BEFORE bold expansion so literal `**` inside `` `**` `` stays untouched.\n"
            "3. Track state booleans `in_code` and `in_list` so fences and consecutive `- ` bullet items wrap cleanly in `<pre><code>...</code></pre>` and `<ul>...</ul>`.\n"
            "4. Complexity: O(N) time and O(N) buffer space."
        ),
        (
            "import html\n"
            "import re\n"
            "from typing import List\n\n\n"
            "def render_safe_markdown(md: str) -> str:\n"
            '    """Render headings, lists, fences, bold, and inline code into XSS-escaped HTML."""\n'
            "    if not md.strip():\n"
            "        return ''\n\n"
            "    def inline(txt: str) -> str:\n"
            "        codes: List[str] = []\n"
            "        def stash(m: re.Match[str]) -> str:\n"
            "            codes.append(f'<code>{html.escape(m.group(1))}</code>')\n"
            "            return f'\\x00CODE{len(codes) - 1}\\x00'\n"
            "        step = re.sub(r'`([^`]+)`', stash, txt)\n"
            "        step = html.escape(step, quote=False)\n"
            "        step = re.sub(r'\\*\\*([^*]+)\\*\\*', r'<strong>\\1</strong>', step)\n"
            "        for i, c in enumerate(codes):\n"
            "            step = step.replace(f'\\x00CODE{i}\\x00', c)\n"
            "        return step\n\n"
            "    out: List[str] = []\n"
            "    in_code = False\n"
            "    code_buf: List[str] = []\n"
            "    list_buf: List[str] = []\n"
            "    for line in md.splitlines():\n"
            "        if line.startswith('```'):\n"
            "            if list_buf:\n"
            "                out.append('<ul>' + ''.join(f'<li>{x}</li>' for x in list_buf) + '</ul>')\n"
            "                list_buf.clear()\n"
            "            if in_code:\n"
            "                out.append('<pre><code>' + html.escape('\\n'.join(code_buf), quote=False) + '</code></pre>')\n"
            "                code_buf.clear()\n"
            "                in_code = False\n"
            "            else:\n"
            "                in_code = True\n"
            "            continue\n"
            "        if in_code:\n"
            "            code_buf.append(line)\n"
            "            continue\n"
            "        if line.startswith('- '):\n"
            "            list_buf.append(inline(line[2:]))\n"
            "            continue\n"
            "        if list_buf:\n"
            "            out.append('<ul>' + ''.join(f'<li>{x}</li>' for x in list_buf) + '</ul>')\n"
            "            list_buf.clear()\n"
            "        hm = re.match(r'^(#{1,3})\\s+(.*)$', line)\n"
            "        if hm:\n"
            "            lvl = len(hm.group(1))\n"
            "            out.append(f'<h{lvl}>{inline(hm.group(2))}</h{lvl}>')\n"
            "        elif line.strip():\n"
            "            out.append(f'<p>{inline(line)}</p>')\n"
            "    if list_buf:\n"
            "        out.append('<ul>' + ''.join(f'<li>{x}</li>' for x in list_buf) + '</ul>')\n"
            "    return '\\n'.join(out)\n"
        ),
    ),
    _mk_fe(
        "fe_responsive_masonry_column_placer",
        "frontend_engineering",
        "Responsive Masonry Grid Column Balancer (Shortest-Column Greedy)",
        "Given card heights `heights: list[int]` and `num_cols >= 1`, place each card sequentially into the currently shortest column (breaking equal-height ties toward leftmost column `0`). Return `(column_height_totals, list_of_col_indices_per_card)`.",
        "layout_masonry_columns",
        [
            "assert layout_masonry_columns([100, 50, 40, 80], 2) == ([100, 170], [0, 1, 1, 1])",
            "assert layout_masonry_columns([10, 10, 10], 2) == ([20, 10], [0, 1, 0])",
            "assert layout_masonry_columns([], 3) == ([0, 0, 0], [])",
            "assert layout_masonry_columns([5, 6], 1) == ([11], [0, 0])",
        ],
        (
            "1. Maintain `(height, col_idx)` min-heap (or scan `O(C)` per card when columns are few) picking minimum `(col_height, col_idx)` so equal-height ties always pick the leftmost column.\n"
            "2. Add card height to the chosen column and append `col_idx` to the assignment list.\n"
            "3. Handle empty card lists and single-column mobile views cleanly.\n"
            "4. Complexity: O(N log C) time and O(N + C) space."
        ),
        (
            "import heapq\n"
            "from typing import List, Tuple\n\n\n"
            "def layout_masonry_columns(heights: List[int], num_cols: int) -> Tuple[List[int], List[int]]:\n"
            '    """Assign variable-height cards greedily to the shortest masonry column."""\n'
            "    c = max(1, int(num_cols))\n"
            "    totals = [0] * c\n"
            "    heap = [(0, i) for i in range(c)]\n"
            "    heapq.heapify(heap)\n"
            "    assigns: List[int] = []\n"
            "    for h in heights:\n"
            "        cur_h, col = heapq.heappop(heap)\n"
            "        totals[col] = cur_h + h\n"
            "        assigns.append(col)\n"
            "        heapq.heappush(heap, (totals[col], col))\n"
            "    return (totals, assigns)\n"
        ),
    ),
    _mk_fe(
        "fe_virtual_scroll_viewport_window",
        "frontend_engineering",
        "Virtual List Scroll Window Calculator (Variable Item Heights + Overscan)",
        "Given item heights `heights: list[int]`, viewport `scroll_top: int`, `viewport_height: int`, and `overscan: int >= 0`, compute `(start_idx, end_idx_exclusive, top_spacer_px, bottom_spacer_px)` using prefix sums + `bisect` so only visible + overscan DOM rows mount.",
        "compute_virtual_scroll_window",
        [
            "assert compute_virtual_scroll_window([50, 50, 50, 50, 50], 60, 80, 0) == (1, 3, 50, 100)",
            "assert compute_virtual_scroll_window([50, 50, 50, 50, 50], 60, 80, 1) == (0, 4, 0, 50)",
            "assert compute_virtual_scroll_window([], 0, 100, 2) == (0, 0, 0, 0)",
            "assert compute_virtual_scroll_window([30, 70], 100, 50, 0) == (2, 2, 100, 0)",
        ],
        (
            "1. Precompute cumulative row bottom offsets `pref[i+1] = pref[i] + heights[i]` (`pref[0] = 0`).\n"
            "2. First visible item has `pref[i + 1] > scroll_top` (`bisect_right(pref, scroll_top) - 1` clamped `>= 0`); first past-bottom item has `pref[j] >= scroll_top + viewport_height` (`bisect_left(pref, scroll_top + viewport_height)`).\n"
            "3. Expand `[start, end)` by `overscan` clamped to `[0, n]`, then `top_spacer = pref[start]` and `bottom_spacer = pref[n] - pref[end]`.\n"
            "4. Complexity: O(N) prefix build (O(log N) query) and O(N) space."
        ),
        (
            "from bisect import bisect_left, bisect_right\n"
            "from typing import List, Tuple\n\n\n"
            "def compute_virtual_scroll_window(\n"
            "    heights: List[int],\n"
            "    scroll_top: int,\n"
            "    viewport_height: int,\n"
            "    overscan: int = 1,\n"
            ") -> Tuple[int, int, int, int]:\n"
            '    """Compute visible virtualized slice and top/bottom padding spacers."""\n'
            "    n = len(heights)\n"
            "    if n == 0:\n"
            "        return (0, 0, 0, 0)\n"
            "    pref = [0] * (n + 1)\n"
            "    for i, h in enumerate(heights):\n"
            "        pref[i + 1] = pref[i] + h\n"
            "    total = pref[n]\n"
            "    st = max(0, scroll_top)\n"
            "    en = st + max(0, viewport_height)\n"
            "    if st >= total:\n"
            "        return (n, n, total, 0)\n"
            "    vis_start = max(0, bisect_right(pref, st) - 1)\n"
            "    vis_end = min(n, bisect_left(pref, en))\n"
            "    s = max(0, vis_start - overscan)\n"
            "    e = min(n, max(s, vis_end) + overscan)\n"
            "    return (s, e, pref[s], total - pref[e])\n"
        ),
    ),
    _mk_fe(
        "fe_url_router_dynamic_params",
        "frontend_engineering",
        "SPA Client Router: Match Static, `:param`, and `*catchall` Segments",
        "Given route templates `routes: list[str]` (in registration priority, supporting literal `'users'`, dynamic `':id'`, and trailing wildcard `'*rest'`) and `pathname: str`, return `(matched_route, params_dict)` favoring exact static matches over `:param` over `*rest`, or `(None, {})` if unmatched.",
        "match_spa_route",
        [
            "r = ['/users/:id', '/users/new', '/files/*path']; assert match_spa_route(r, '/users/new') == ('/users/new', {})",
            "r = ['/users/:id', '/files/*path']; assert match_spa_route(r, '/users/42') == ('/users/:id', {'id': '42'})",
            "r = ['/files/*path']; assert match_spa_route(r, '/files/a/b/c.png') == ('/files/*path', {'path': 'a/b/c.png'})",
            "assert match_spa_route(['/a'], '/b') == (None, {})",
        ],
        (
            "1. Split normalized paths on `'/'` (ignoring empty trailing segments; `'/'` -> `[]`).\n"
            "2. Score matched segments by specificity (`literal = 3`, `:param = 2`, `*catchall = 1` capturing remainder joined with `'/'`) so `/users/new` deterministically beats `/users/:id` regardless of registration order!\n"
            "3. Guard trailing `*catchall` on empty rest or deep subpaths cleanly.\n"
            "4. Complexity: O(R * S) time and O(S) segment space."
        ),
        (
            "from typing import Dict, List, Optional, Tuple\n\n\n"
            "def match_spa_route(routes: List[str], pathname: str) -> Tuple[Optional[str], Dict[str, str]]:\n"
            '    """Match SPA route pathname with specificity ranking: static > :param > *rest."""\n'
            "    p_segs = [x for x in pathname.strip('/').split('/') if x]\n"
            "    best: Optional[Tuple[Tuple[int, ...], str, Dict[str, str]]] = None\n"
            "    for rt in routes:\n"
            "        r_segs = [x for x in rt.strip('/').split('/') if x]\n"
            "        params: Dict[str, str] = {}\n"
            "        ranks: List[int] = []\n"
            "        matched = True\n"
            "        i = 0\n"
            "        while i < len(r_segs):\n"
            "            rs = r_segs[i]\n"
            "            if rs.startswith('*'):\n"
            "                params[rs[1:] or 'rest'] = '/'.join(p_segs[i:])\n"
            "                ranks.append(1)\n"
            "                i = len(r_segs)\n"
            "                p_matched_all = True\n"
            "                break\n"
            "            if i >= len(p_segs):\n"
            "                matched = False\n"
            "                break\n"
            "            if rs.startswith(':'):\n"
            "                params[rs[1:]] = p_segs[i]\n"
            "                ranks.append(2)\n"
            "            elif rs == p_segs[i]:\n"
            "                ranks.append(3)\n"
            "            else:\n"
            "                matched = False\n"
            "                break\n"
            "            i += 1\n"
            "        else:\n"
            "            p_matched_all = (len(p_segs) == len(r_segs))\n"
            "        if matched and p_matched_all:\n"
            "            cand = (tuple(ranks), rt, params)\n"
            "            if best is None or cand[0] > best[0]:\n"
            "                best = cand\n"
            "    return (best[1], best[2]) if best else (None, {})\n"
        ),
    ),
    _mk_fe(
        "fe_a11y_heading_outline_audit",
        "frontend_engineering",
        "Accessibility Heading Outline Auditor (Detect Skipped Levels & Multiple H1)",
        "Given heading tag levels `levels: list[int]` (`1..6` in document order), validate accessibility outline rules: (1) warn `'NO_H1'` if `1` never appears or `'MULTIPLE_H1'` if `1` appears more than once; (2) warn `'SKIPPED_LEVEL:h{prev}->h{curr}'` whenever `curr > prev + 1`. Return list of issue strings.",
        "audit_heading_outline",
        [
            "assert audit_heading_outline([1, 2, 3, 2]) == []",
            "assert audit_heading_outline([1, 3]) == ['SKIPPED_LEVEL:h1->h3']",
            "assert audit_heading_outline([1, 1, 2]) == ['MULTIPLE_H1']",
            "assert audit_heading_outline([2, 3]) == ['NO_H1']",
        ],
        (
            "1. Screen-reader landmark navigation expects one `<h1>` and non-skipping descending levels (`h1 -> h2 -> h3`, though stepping back up `h3 -> h2` is valid!).\n"
            "2. Count `1` occurrences for `NO_H1` / `MULTIPLE_H1` and check adjacent pairs `(prev, curr)` for `curr - prev > 1`.\n"
            "3. Handle empty heading lists (`['NO_H1']`) cleanly.\n"
            "4. Complexity: O(N) time and O(N) issue list space."
        ),
        (
            "from typing import List\n\n\n"
            "def audit_heading_outline(levels: List[int]) -> List[str]:\n"
            '    """Audit HTML heading hierarchy for missing/duplicate H1 and skipped levels."""\n'
            "    issues: List[str] = []\n"
            "    h1_cnt = sum(1 for x in levels if x == 1)\n"
            "    if h1_cnt == 0:\n"
            "        issues.append('NO_H1')\n"
            "    elif h1_cnt > 1:\n"
            "        issues.append('MULTIPLE_H1')\n"
            "    for i in range(1, len(levels)):\n"
            "        if levels[i] > levels[i - 1] + 1:\n"
            "            issues.append(f'SKIPPED_LEVEL:h{levels[i - 1]}->h{levels[i]}')\n"
            "    return issues\n"
        ),
    ),
    _mk_fe(
        "fe_form_dirty_field_tracker",
        "frontend_engineering",
        "Reactive Form Dirty-State & Validation Diff Computer",
        "Given `initial: dict[str, str]`, `current: dict[str, str]`, and `validators: dict[str, str]` (`'nonempty'` | `'email'` | `'digits'`), return `{'dirty_fields': sorted_changed, 'errors': {field: err_code}, 'can_submit': bool(dirty and not errors)}`.",
        "evaluate_form_state",
        [
            "res = evaluate_form_state({'name':'Ada','mail':'a@b.c'}, {'name':'Ada','mail':'new@b.c'}, {'name':'nonempty','mail':'email'}); assert res == {'dirty_fields':['mail'], 'errors':{}, 'can_submit':True}",
            "res = evaluate_form_state({'name':'Ada'}, {'name':''}, {'name':'nonempty'}); assert res == {'dirty_fields':['name'], 'errors':{'name':'nonempty'}, 'can_submit':False}",
            "res = evaluate_form_state({'name':'Ada'}, {'name':'Ada'}, {'name':'nonempty'}); assert res['can_submit'] is False and res['dirty_fields'] == []",
            "assert evaluate_form_state({}, {'pin':'12a'}, {'pin':'digits'})['errors'] == {'pin':'digits'}",
        ],
        (
            "1. Compute `dirty_fields` symmetrically over `set(initial) | set(current)` where values differ (`initial.get(k) != current.get(k)`).\n"
            "2. Run field validators across current values (`nonempty`: `val.strip() != ''`; `email`: `'@' in val and '.' in val.split('@')[-1]`; `digits`: `val.isdigit()`).\n"
            "3. Submit button activates ONLY when at least one field is dirty AND zero validation errors remain.\n"
            "4. Complexity: O(F) time and O(F) space."
        ),
        (
            "from typing import Any, Dict, List\n\n\n"
            "def evaluate_form_state(\n"
            "    initial: Dict[str, str],\n"
            "    current: Dict[str, str],\n"
            "    validators: Dict[str, str],\n"
            ") -> Dict[str, Any]:\n"
            '    """Compute form dirty fields, field validation errors, and can_submit flag."""\n'
            "    dirty = sorted(k for k in (set(initial) | set(current)) if initial.get(k) != current.get(k))\n"
            "    errors: Dict[str, str] = {}\n"
            "    for field, rule in validators.items():\n"
            "        val = current.get(field, '')\n"
            "        if rule == 'nonempty' and not val.strip():\n"
            "            errors[field] = 'nonempty'\n"
            "        elif rule == 'digits' and not val.isdigit():\n"
            "            errors[field] = 'digits'\n"
            "        elif rule == 'email':\n"
            "            parts = val.strip().split('@')\n"
            "            if len(parts) != 2 or not parts[0] or '.' not in parts[1]:\n"
            "                errors[field] = 'email'\n"
            "    return {'dirty_fields': dirty, 'errors': errors, 'can_submit': bool(dirty and not errors)}\n"
        ),
    ),
    _mk_fe(
        "fe_drag_reorder_array_move",
        "frontend_engineering",
        "Drag-and-Drop List Reorder (`array_move` Preserving Stability & Bounds)",
        "Implement `array_move_item(items: list[str], from_idx: int, to_idx: int) -> list[str]` returning a NEW list with element at `from_idx` moved cleanly to `to_idx` (raising no crash on equal indices or clamping/returning copy on out-of-range indices).",
        "array_move_item",
        [
            "assert array_move_item(['a', 'b', 'c', 'd'], 1, 3) == ['a', 'c', 'd', 'b']",
            "assert array_move_item(['a', 'b', 'c', 'd'], 3, 0) == ['d', 'a', 'b', 'c']",
            "assert array_move_item(['a', 'b'], 1, 1) == ['a', 'b']",
            "assert array_move_item([], 0, 0) == []",
        ],
        (
            "1. Immutable array-move semantics: never mutate the caller's list in place (`out = list(items)`), otherwise React/Vue state diffing misses updates!\n"
            "2. Check `0 <= from_idx < len(items)` and clamp `to_idx` into `[0, len(items) - 1]`, popping `item = out.pop(from_idx)` and inserting `out.insert(to_idx, item)` (notice Python's `insert` handles post-pop index shifting accurately for both forward and backward drags!).\n"
            "3. Handle empty lists and out-of-bounds `from_idx` gracefully.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List\n\n\n"
            "def array_move_item(items: List[str], from_idx: int, to_idx: int) -> List[str]:\n"
            '    """Immutably move element from from_idx to to_idx for drag-and-drop lists."""\n'
            "    if not items or not (0 <= from_idx < len(items)):\n"
            "        return list(items)\n"
            "    out = list(items)\n"
            "    clamped_to = min(len(out) - 1, max(0, to_idx))\n"
            "    item = out.pop(from_idx)\n"
            "    out.insert(clamped_to, item)\n"
            "    return out\n"
        ),
    ),
    _mk_fe(
        "fe_svg_sparkline_polyline_coords",
        "frontend_engineering",
        "Zero-CDN SVG Sparkline Generator: Map Values to Viewport Polyline Points",
        "Given numeric samples `values: list[float]`, `width: float`, `height: float`, and `pad: float`, normalize samples into `(x, y)` coordinates (remember SVG `y` increases DOWNWARD so `max_val` maps to `pad` and `min_val` maps to `height - pad`; flat lines center at `height / 2`) rounded to 1 decimal place as `'x1,y1 x2,y2 ...'`.",
        "svg_sparkline_points",
        [
            "assert svg_sparkline_points([0.0, 5.0, 10.0], 120.0, 40.0, 10.0) == '10.0,30.0 60.0,20.0 110.0,10.0'",
            "assert svg_sparkline_points([5.0, 5.0], 100.0, 20.0, 0.0) == '0.0,10.0 100.0,10.0'",
            "assert svg_sparkline_points([7.0], 100.0, 40.0, 10.0) == '50.0,20.0'",
            "assert svg_sparkline_points([], 100.0, 40.0, 5.0) == ''",
        ],
        (
            "1. SVG coordinate inversion: map value `v` across `[lo, hi]` to `y = (height - pad) - ((v - lo) / span) * (height - 2 * pad)` so peaks appear at the top.\n"
            "2. Guard zero-span flat series (`hi == lo` -> center vertically at `height / 2.0`) and single-sample series (center horizontally at `width / 2.0`) to prevent division by zero!\n"
            "3. Handle empty series returning `''` cleanly.\n"
            "4. Complexity: O(N) time and O(N) string space."
        ),
        (
            "from typing import List\n\n\n"
            "def svg_sparkline_points(values: List[float], width: float, height: float, pad: float = 4.0) -> str:\n"
            '    """Convert numeric samples into SVG polyline point coordinates."""\n'
            "    n = len(values)\n"
            "    if n == 0:\n"
            "        return ''\n"
            "    if n == 1:\n"
            "        return f'{round(width / 2.0, 1)},{round(height / 2.0, 1)}'\n"
            "    lo, hi = min(values), max(values)\n"
            "    span = hi - lo\n"
            "    usable_w = max(0.0, width - 2.0 * pad)\n"
            "    usable_h = max(0.0, height - 2.0 * pad)\n"
            "    pts: List[str] = []\n"
            "    for i, v in enumerate(values):\n"
            "        x = pad + (i / (n - 1)) * usable_w\n"
            "        y = (height / 2.0) if span == 0.0 else ((height - pad) - ((v - lo) / span) * usable_h)\n"
            "        pts.append(f'{round(x, 1)},{round(y, 1)}')\n"
            "    return ' '.join(pts)\n"
        ),
    ),
    _mk_fe(
        "fe_html_entity_unescape_and_strip_tags",
        "frontend_engineering",
        "DOM Text Extractor: Strip HTML Tags & Decode Entities Safely (`html.parser`)",
        "Using `html.parser.HTMLParser`, extract visible plain text from `raw_html: str`, ignoring `<script>` and `<style>` blocks, inserting a single space on block boundaries (`p`, `div`, `br`, `li`), collapsing consecutive whitespace to single spaces, and decoding HTML entities.",
        "extract_visible_html_text",
        [
            "assert extract_visible_html_text('<p>Hello &amp; <b>world</b></p><script>bad()</script><p>Next</p>') == 'Hello & world Next'",
            "assert extract_visible_html_text('<style>.a{color:red}</style>Hi<br>There') == 'Hi There'",
            "assert extract_visible_html_text('') == ''",
            "assert extract_visible_html_text('<div>1 &lt; 2</div>') == '1 < 2'",
        ],
        (
            "1. Subclass `HTMLParser(convert_charrefs=True)` so standard entities (`&amp;`, `&lt;`, numeric refs) decode automatically in C/Python.\n"
            "2. Track `skip_depth` across `script` and `style` elements so script/CSS tokens never pollute extracted copy.\n"
            "3. Emit whitespace around block tags (`p`, `div`, `li`, `br`, `h1..h6`) and collapse whitespace runs via `' '.join(parts).split()`.\n"
            "4. Complexity: O(N) scan time and O(N) buffer space."
        ),
        (
            "import re\n"
            "from html.parser import HTMLParser\n"
            "from typing import List\n\n\n"
            "def extract_visible_html_text(raw_html: str) -> str:\n"
            '    """Extract normalized visible plain text from HTML skipping script/style."""\n'
            "    if not raw_html:\n"
            "        return ''\n"
            "    blocks = {'p', 'div', 'li', 'br', 'tr', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'}\n\n"
            "    class _Text(HTMLParser):\n"
            "        def __init__(self) -> None:\n"
            "            super().__init__(convert_charrefs=True)\n"
            "            self.chunks: List[str] = []\n"
            "            self.skip = 0\n\n"
            "        def handle_starttag(self, tag: str, attrs: list) -> None:\n"
            "            t = tag.lower()\n"
            "            if t in ('script', 'style'):\n"
            "                self.skip += 1\n"
            "            elif not self.skip and t in blocks:\n"
            "                self.chunks.append(' ')\n\n"
            "        def handle_endtag(self, tag: str) -> None:\n"
            "            t = tag.lower()\n"
            "            if t in ('script', 'style'):\n"
            "                self.skip = max(0, self.skip - 1)\n"
            "            elif not self.skip and t in blocks:\n"
            "                self.chunks.append(' ')\n\n"
            "        def handle_data(self, data: str) -> None:\n"
            "            if not self.skip:\n"
            "                self.chunks.append(data)\n\n"
            "    p = _Text()\n"
            "    p.feed(raw_html)\n"
            "    p.close()\n"
            "    return re.sub(r'\\s+', ' ', ''.join(p.chunks)).strip()\n"
        ),
    ),
    _mk_fe(
        "fe_i18n_icu_plural_format",
        "frontend_engineering",
        "Frontend i18n Template Formatter (`{count}` + `zero`/`one`/`other` Pluralization)",
        "Implement `format_i18n_plural(templates: dict[str, str], count: int, vars_map: dict[str, str]) -> str`: choose key `'zero'` (if `count == 0` and `'zero'` exists), `'one'` (if `count == 1` and `'one'` exists), else `'other'`, and substitute `{count}` plus any `{key}` placeholders literally without failing on stray braces.",
        "format_i18n_plural",
        [
            "t = {'zero':'No items in {box}','one':'1 item in {box}','other':'{count} items in {box}'}; assert format_i18n_plural(t, 0, {'box':'cart'}) == 'No items in cart'",
            "t = {'one':'1 file','other':'{count} files'}; assert format_i18n_plural(t, 1, {}) == '1 file' and format_i18n_plural(t, 5, {}) == '5 files'",
            "t = {'other':'{count} items'}; assert format_i18n_plural(t, 0, {}) == '0 items'",
            "t = {'other':'{unknown}'}; assert format_i18n_plural(t, 2, {}) == '{unknown}'",
        ],
        (
            "1. Select plural category `'zero'` -> `'one'` -> `'other'` falling back cleanly to `'other'` when `'zero'`/`'one'` are omitted.\n"
            "2. Use single-pass regex `re.sub(r'\\{([A-Za-z0-9_]+)\\}', ...)` rather than `str.format`, so unknown placeholders or replaced values containing `{` never crash or double-expand!\n"
            "3. Merge `'count': str(count)` over `vars_map` cleanly.\n"
            "4. Complexity: O(L) template length time and O(L) space."
        ),
        (
            "import re\n"
            "from typing import Dict\n\n\n"
            "def format_i18n_plural(templates: Dict[str, str], count: int, vars_map: Dict[str, str]) -> str:\n"
            '    """Select plural template and interpolate placeholders safely in a single pass."""\n'
            "    if count == 0 and 'zero' in templates:\n"
            "        tpl = templates['zero']\n"
            "    elif count == 1 and 'one' in templates:\n"
            "        tpl = templates['one']\n"
            "    else:\n"
            "        tpl = templates.get('other', '')\n"
            "    merged = dict(vars_map)\n"
            "    merged['count'] = str(count)\n"
            "    return re.sub(r'\\{([A-Za-z0-9_]+)\\}', lambda m: merged.get(m.group(1), m.group(0)), tpl)\n"
        ),
    ),
    _mk_fe(
        "fe_css_flexbox_grow_distribute",
        "frontend_engineering",
        "CSS Flexbox 1D Main-Axis `flex-grow` Space Distribution (With `max-width` Clamping)",
        "Given `container_width: float` and flex items `[(base_px, grow_weight, max_px_or_none)]`, first subtract `sum(base_px)`. While remaining free space `> 0` and unclamped growable items exist, distribute remaining space proportionally to `grow_weight` and freeze any item hitting `max_px`, returning rounded `[final_px]` widths.",
        "flexbox_grow_layout",
        [
            "assert flexbox_grow_layout(300.0, [(50.0, 1.0, None), (50.0, 1.0, None)]) == [150.0, 150.0]",
            "assert flexbox_grow_layout(300.0, [(50.0, 1.0, 100.0), (50.0, 1.0, None)]) == [100.0, 200.0]",
            "assert flexbox_grow_layout(80.0, [(50.0, 1.0, None), (50.0, 1.0, None)]) == [50.0, 50.0]",
            "assert flexbox_grow_layout(200.0, []) == []",
        ],
        (
            "1. CSS Flexbox sizing freezes violating items iteratively: if item `i` exceeds `max_px`, clamp it to `max_px`, remove its `grow_weight` from the pool, and redistribute remaining free space across remaining unclamped items!\n"
            "2. If free space `<= 0` (no shrink requested) or `sum(grow) == 0`, return base widths directly.\n"
            "3. Handle empty item lists cleanly.\n"
            "4. Complexity: O(N^2) worst-case freeze iterations and O(N) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def flexbox_grow_layout(\n"
            "    container_width: float,\n"
            "    items: List[Tuple[float, float, Optional[float]]],\n"
            ") -> List[float]:\n"
            '    """Resolve CSS flex-grow widths iteratively respecting optional max-width caps."""\n'
            "    if not items:\n"
            "        return []\n"
            "    widths = [float(b) for b, _g, _m in items]\n"
            "    rem = container_width - sum(widths)\n"
            "    if rem <= 1e-9:\n"
            "        return [round(w, 2) for w in widths]\n"
            "    frozen = [g <= 0.0 or (mx is not None and b >= mx) for b, g, mx in items]\n"
            "    while rem > 1e-9:\n"
            "        tot_g = sum(items[i][1] for i in range(len(items)) if not frozen[i])\n"
            "        if tot_g <= 0.0:\n"
            "            break\n"
            "        over = False\n"
            "        for i, (_b, g, mx) in enumerate(items):\n"
            "            if frozen[i]:\n"
            "                continue\n"
            "            w = widths[i] + rem * (g / tot_g)\n"
            "            if mx is not None and w > mx + 1e-9:\n"
            "                rem -= float(mx) - widths[i]\n"
            "                widths[i] = float(mx)\n"
            "                frozen[i] = True\n"
            "                over = True\n"
            "        if not over:\n"
            "            for i, (_b, g, _mx) in enumerate(items):\n"
            "                if not frozen[i]:\n"
            "                    widths[i] += rem * (g / tot_g)\n"
            "            break\n"
            "    return [round(w, 2) for w in widths]\n"
        ),
    ),
    _mk_fe(
        "fe_table_column_sort_stable_multi",
        "frontend_engineering",
        "Multi-Column DataGrid Stable Sorter (Typed Nulls-Last Semantics)",
        "Given table rows `rows: list[dict[str, Any]]` and sort keys `sort_spec: list[tuple[str, bool]]` `(col, desc)`, sort rows stably placing `None` values ALWAYS LAST regardless of ascending or descending order.",
        "sort_grid_rows",
        [
            "r = [{'k':None,'id':1},{'k':2,'id':2},{'k':1,'id':3}]; assert [x['id'] for x in sort_grid_rows(r, [('k', False)])] == [3, 2, 1]",
            "r = [{'k':None,'id':1},{'k':2,'id':2},{'k':1,'id':3}]; assert [x['id'] for x in sort_grid_rows(r, [('k', True)])] == [2, 3, 1]",
            "assert sort_grid_rows([], [('a', False)]) == []",
            "r = [{'a':1,'b':'y'},{'a':1,'b':'x'}]; assert [x['b'] for x in sort_grid_rows(r, [('a',True),('b',False)])] == ['x','y']",
        ],
        (
            "1. Python's Timsort is guaranteed stable, so applying secondary-to-primary sort keys (`reversed(sort_spec)`) preserves multi-column priority cleanly!\n"
            "2. Crucially, `None` vs `int`/`str` raises `TypeError` on direct comparison AND naive `reverse=True` would push `None` to the TOP! Partition non-null and `None` rows separately per key pass (`non_null + nulls`) so `None` ALWAYS lands last!\n"
            "3. Handle empty row lists cleanly without mutating caller dicts.\n"
            "4. Complexity: O(K * N log N) time and O(N) space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def sort_grid_rows(\n"
            "    rows: List[Dict[str, Any]],\n"
            "    sort_spec: List[Tuple[str, bool]],\n"
            ") -> List[Dict[str, Any]]:\n"
            '    """Multi-column stable DataGrid sort keeping None values last in both directions."""\n'
            "    out = list(rows)\n"
            "    for col, desc in reversed(sort_spec):\n"
            "        non_null = [r for r in out if r.get(col) is not None]\n"
            "        nulls = [r for r in out if r.get(col) is None]\n"
            "        non_null.sort(key=lambda r: r.get(col), reverse=desc)\n"
            "        out = non_null + nulls\n"
            "    return out\n"
        ),
    ),
    _mk_fe(
        "fe_toast_stack_eviction_manager",
        "frontend_engineering",
        "UI Toast Notification Queue Manager (Max Visible Cap + TTL Expiry)",
        "Simulate a toast notification stack (`max_visible >= 1`) over chronological events: `('add', toast_id, ts, ttl_ms)` and `('tick', '', ts, 0)`. Evict expired toasts (`ts >= expires_at`) on every event; if adding exceeds `max_visible`, evict the oldest active toast first (unless `toast_id` updates/deduplicates an existing active toast in-place!). Return active `[toast_id]` oldest-to-newest.",
        "simulate_toast_queue",
        [
            "ev = [('add','t1',0,100),('add','t2',10,100),('add','t3',20,100),('tick','',110,0)]; assert simulate_toast_queue(ev, 2) == ['t3']",
            "ev = [('add','t1',0,50),('add','t1',40,100),('tick','',80,0)]; assert simulate_toast_queue(ev, 3) == ['t1']",
            "assert simulate_toast_queue([], 3) == []",
            "assert simulate_toast_queue([('add','a',0,10),('tick','',10,0)], 2) == []",
        ],
        (
            "1. Purge expired entries (`ts >= expires_at`) before processing each `'add'` so stale toasts never displace fresh notifications.\n"
            "2. Updating an existing `toast_id` refreshes its `expires_at` and moves it to newest without consuming an extra slot; otherwise evict index `0` when at capacity `max_visible`.\n"
            "3. Handle empty logs and exact expiration boundaries cleanly.\n"
            "4. Complexity: O(N * K) time for `K <= max_visible` and O(K) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def simulate_toast_queue(\n"
            "    events: List[Tuple[str, str, int, int]],\n"
            "    max_visible: int,\n"
            ") -> List[str]:\n"
            '    """Simulate deduplicating bounded toast notification stack with TTL expiry."""\n'
            "    cap = max(1, int(max_visible))\n"
            "    active: List[Tuple[str, int]] = []\n"
            "    for op, tid, ts, ttl in events:\n"
            "        active = [(i, exp) for i, exp in active if ts < exp]\n"
            "        if op == 'add':\n"
            "            active = [(i, exp) for i, exp in active if i != tid]\n"
            "            if len(active) >= cap:\n"
            "                active.pop(0)\n"
            "            active.append((tid, ts + ttl))\n"
            "    return [i for i, _exp in active]\n"
        ),
    ),
    _mk_fe(
        "fe_keyboard_shortcut_canonicalizer",
        "frontend_engineering",
        "Cross-Platform Shortcut Normalizer (`Cmd/Ctrl + Shift + Alt + Key`)",
        "Normalize shortcut strings like `'shift+Ctrl+k'` or `'Meta + option + P'` into canonical `'Ctrl+Shift+Alt+Meta+<Key>'` order (`Ctrl`, `Shift`, `Alt`, `Meta` sorted in fixed modifier order, uppercase single-letter keys or TitleCase named keys like `Enter`/`Escape`/`ArrowUp`), deduplicating repeated modifiers.",
        "normalize_shortcut",
        [
            "assert normalize_shortcut('shift + ctrl + k') == 'Ctrl+Shift+K'",
            "assert normalize_shortcut('cmd+option+enter') == 'Alt+Meta+Enter'",
            "assert normalize_shortcut('CTRL+ctrl+Space') == 'Ctrl+Space'",
            "assert normalize_shortcut('') == ''",
        ],
        (
            "1. Map platform aliases (`cmd`/`command`/`super` -> `'Meta'`, `control`/`ctrl` -> `'Ctrl'`, `option`/`alt` -> `'Alt'`, `shift` -> `'Shift'`).\n"
            "2. Emit modifiers in fixed canonical order `('Ctrl', 'Shift', 'Alt', 'Meta')` regardless of user input ordering, deduplicating repeats via a set.\n"
            "3. Capitalize single ASCII keys (`k` -> `K`) and preserve PascalCase key names (`Enter`, `ArrowUp`), returning `''` on empty input.\n"
            "4. Complexity: O(L) string time and O(L) space."
        ),
        (
            "from typing import List, Set\n\n\n"
            "def normalize_shortcut(spec: str) -> str:\n"
            '    """Canonicalize keyboard shortcut string to Ctrl+Shift+Alt+Meta+Key form."""\n'
            "    if not spec.strip():\n"
            "        return ''\n"
            "    alias = {\n"
            "        'ctrl': 'Ctrl', 'control': 'Ctrl', 'shift': 'Shift',\n"
            "        'alt': 'Alt', 'option': 'Alt', 'meta': 'Meta',\n"
            "        'cmd': 'Meta', 'command': 'Meta', 'super': 'Meta',\n"
            "    }\n"
            "    mods: Set[str] = set()\n"
            "    key = ''\n"
            "    for raw in spec.split('+'):\n"
            "        tok = raw.strip()\n"
            "        if not tok:\n"
            "            continue\n"
            "        low = tok.lower()\n"
            "        if low in alias:\n"
            "            mods.add(alias[low])\n"
            "        elif len(tok) == 1:\n"
            "            key = tok.upper()\n"
            "        else:\n"
            "            key = tok[0].upper() + tok[1:]\n"
            "    ordered: List[str] = [m for m in ('Ctrl', 'Shift', 'Alt', 'Meta') if m in mods]\n"
            "    if key:\n"
            "        ordered.append(key)\n"
            "    return '+'.join(ordered)\n"
        ),
    ),
    _mk_fe(
        "fe_text_highlight_merge_ranges",
        "frontend_engineering",
        "Search Result Snippet Highlighter: Merge Overlapping Match Spans",
        "Given `text: str` and raw inclusive-exclusive match intervals `spans: list[tuple[int, int]]`, clamp bounds to `[0, len(text)]`, drop empty spans, merge overlapping or touching spans, and wrap matched segments in `<mark>...</mark>` while HTML-escaping both matched and unmatched text.",
        "highlight_text_spans",
        [
            "assert highlight_text_spans('hello <world>', [(0, 2), (1, 5), (7, 12)]) == '<mark>hello</mark> &lt;<mark>world</mark>&gt;'",
            "assert highlight_text_spans('abc', []) == 'abc'",
            "assert highlight_text_spans('<b>', [(0, 3)]) == '<mark>&lt;b&gt;</mark>'",
            "assert highlight_text_spans('', [(0, 5)]) == ''",
        ],
        (
            "1. Merging overlapping/touching highlight spans BEFORE rendering prevents malformed nested `<mark><mark>...</mark></mark>` DOM nodes.\n"
            "2. Clamp spans `[max(0, s), min(n, e)]`, skip `s >= e`, sort by `(s, e)`, and coalesce whenever `s <= prev_e`.\n"
            "3. HTML-escape every plain and highlighted slice so search text containing `<` or `&` never breaks markup.\n"
            "4. Complexity: O(M log M + N) time and O(N + M) space."
        ),
        (
            "import html\n"
            "from typing import List, Tuple\n\n\n"
            "def highlight_text_spans(text: str, spans: List[Tuple[int, int]]) -> str:\n"
            '    """Merge overlapping highlight spans and render XSS-escaped <mark> snippets."""\n'
            "    n = len(text)\n"
            "    if n == 0 or not spans:\n"
            "        return html.escape(text, quote=False)\n"
            "    clean = sorted((max(0, s), min(n, e)) for s, e in spans if max(0, s) < min(n, e))\n"
            "    if not clean:\n"
            "        return html.escape(text, quote=False)\n"
            "    merged: List[List[int]] = [[clean[0][0], clean[0][1]]]\n"
            "    for s, e in clean[1:]:\n"
            "        if s <= merged[-1][1]:\n"
            "            if e > merged[-1][1]:\n"
            "                merged[-1][1] = e\n"
            "        else:\n"
            "            merged.append([s, e])\n"
            "    parts: List[str] = []\n"
            "    pos = 0\n"
            "    for s, e in merged:\n"
            "        if pos < s:\n"
            "            parts.append(html.escape(text[pos:s], quote=False))\n"
            "        parts.append('<mark>' + html.escape(text[s:e], quote=False) + '</mark>')\n"
            "        pos = e\n"
            "    if pos < n:\n"
            "        parts.append(html.escape(text[pos:], quote=False))\n"
            "    return ''.join(parts)\n"
        ),
    ),
    # --- Cross-Platform & Windows PowerShell / CLI Automation (34) ---
    _mk_fe(
        "cli_ps51_quote_argument",
        "cli_automation",
        "Windows PowerShell 5.1 Argument Escaper (`'...'` Single-Quote Rules)",
        "Implement `ps_quote_arg(arg: str) -> str` for safely passing arbitrary strings (containing spaces, `$`, `` ` ``, `;`, `&&`, or single quotes `'`) to PowerShell: wrap in single quotes doubling any internal `'` as `''` (because PowerShell single-quoted strings do zero `$var` or backtick expansion!), or pass clean `[A-Za-z0-9_./:\\-]+` tokens unquoted.",
        "ps_quote_arg",
        [
            "assert ps_quote_arg('simple.txt') == 'simple.txt'",
            "assert ps_quote_arg(\"it's $HOME; calc\") == \"'it''s $HOME; calc'\"",
            "assert ps_quote_arg('') == \"''\"",
            "assert ps_quote_arg('C:\\\\Program Files\\\\app.exe') == \"'C:\\\\Program Files\\\\app.exe'\"",
        ],
        (
            "1. Unlike POSIX `shlex.quote` or Windows `cmd`, PowerShell interprets `$var` and `` `n `` inside double quotes AND splits unquoted `;` or spaces.\n"
            "2. Inside PowerShell `'...'` single-quoted literals, NOTHING expands except `''` (which encodes a literal `'`), making single-quoting with `'`->`''` injection-safe for `$env`, subexpressions `$(...)`, and semicolons!\n"
            "3. Leave empty string as `''` and pure safe path/flag chars unquoted.\n"
            "4. Complexity: O(L) time and space."
        ),
        (
            "import re\n\n\n"
            "def ps_quote_arg(arg: str) -> str:\n"
            '    """Quote an argument safely for Windows PowerShell 5.1 single-quote literal rules."""\n'
            "    if arg == '':\n"
            "        return \"''\"\n"
            "    if re.fullmatch(r'[A-Za-z0-9_./:\\\\-]+', arg):\n"
            "        return arg\n"
            "    return \"'\" + arg.replace(\"'\", \"''\") + \"'\"\n"
        ),
    ),
    _mk_fe(
        "cli_ps51_chain_linter",
        "cli_automation",
        "PowerShell 5.1 Script Linter: Flag Unquoted `&&`/`||` & Rewrite to `;` + `$LASTEXITCODE`",
        "Windows PowerShell 5.1 rejects Bash `&&` / `||` operators outside quotes. Write `lint_ps51_chain_operators(cmd: str) -> tuple[bool, list[int]]` scanning outside single/double quotes (respecting PowerShell `' '' '` and `` `\" `` escapes) and returning `(has_bash_chain, 0based_offsets)`.",
        "lint_ps51_chain_operators",
        [
            "assert lint_ps51_chain_operators('git add . && git commit') == (True, [10])",
            "assert lint_ps51_chain_operators('git add .; if ($LASTEXITCODE -eq 0) { git commit }') == (False, [])",
            "assert lint_ps51_chain_operators('echo \"a && b\" || dir') == (True, [14])",
            "assert lint_ps51_chain_operators(\"echo 'x && y || z'\") == (False, [])",
        ],
        (
            "1. Track single-quote (`''` escape) and double-quote (`` ` `` backtick escape) lexer states character-by-character so `&&` or `||` inside string literals like `echo \"a && b\"` are NOT flagged!\n"
            "2. Whenever state is unquoted and `cmd[i:i+2]` is `'&&'` or `'||'`, record `i` and advance by 2.\n"
            "3. Handle empty strings and nested quotes cleanly.\n"
            "4. Complexity: O(L) single-pass lexer time and O(1) state space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def lint_ps51_chain_operators(cmd: str) -> Tuple[bool, List[int]]:\n"
            '    """Detect unquoted Bash && or || chain operators incompatible with PowerShell 5.1."""\n'
            "    hits: List[int] = []\n"
            "    in_sq = False\n"
            "    in_dq = False\n"
            "    i = 0\n"
            "    n = len(cmd)\n"
            "    while i < n:\n"
            "        ch = cmd[i]\n"
            "        if in_sq:\n"
            "            if ch == \"'\":\n"
            "                if i + 1 < n and cmd[i + 1] == \"'\":\n"
            "                    i += 2\n"
            "                    continue\n"
            "                in_sq = False\n"
            "        elif in_dq:\n"
            "            if ch == '`':\n"
            "                i += 2\n"
            "                continue\n"
            "            if ch == '\"':\n"
            "                in_dq = False\n"
            "        else:\n"
            "            if ch == \"'\":\n"
            "                in_sq = True\n"
            "            elif ch == '\"':\n"
            "                in_dq = True\n"
            "            elif i + 1 < n and cmd[i:i + 2] in ('&&', '||'):\n"
            "                hits.append(i)\n"
            "                i += 2\n"
            "                continue\n"
            "        i += 1\n"
            "    return (len(hits) > 0, hits)\n"
        ),
    ),
    _mk_fe(
        "cli_pure_path_normalizer_posix_win",
        "cli_automation",
        "Cross-Platform Pure-String Path Canonicalizer (Without `os`/`pathlib`)",
        "Implement `normalize_cross_path(raw: str) -> str` converting Windows backslashes `\\` to `/`, collapsing redundant `//` and `.` segments, resolving `..` safely (keeping leading `..` on relative paths while clamping at root `/` or drive root `C:/`), and preserving Windows drive prefix `C:/`.",
        "normalize_cross_path",
        [
            "assert normalize_cross_path('C:\\\\explore\\\\ai-infra\\\\..\\\\Repo2Gal//') == 'C:/explore/Repo2Gal'",
            "assert normalize_cross_path('/a/b/../../..') == '/'",
            "assert normalize_cross_path('a/./b/../../c') == 'c'",
            "assert normalize_cross_path('../a/b/..') == '../a'",
        ],
        (
            "1. Normalize `'\\\\'` -> `'/'` and extract optional root prefix (`'C:/'` Windows drive root or `'/'` POSIX root) so `..` clamping never climbs above the drive/root!\n"
            "2. Walk remaining split segments: skip `''` and `'.'`; on `'..'`, pop from stack if stack top is a real segment, else push `'..'` ONLY when unrooted (`not root`).\n"
            "3. Rejoin `root + '/'.join(stack)` (or `'.'` if empty relative path).\n"
            "4. Complexity: O(L) time and O(L) segment stack space."
        ),
        (
            "import re\n"
            "from typing import List\n\n\n"
            "def normalize_cross_path(raw: str) -> str:\n"
            '    """Canonicalize Windows or POSIX path into forward-slash normal form."""\n'
            "    s = raw.replace('\\\\', '/')\n"
            "    root = ''\n"
            "    if re.match(r'^[A-Za-z]:/', s):\n"
            "        root = s[:3]\n"
            "        rest = s[3:]\n"
            "    elif s.startswith('/'):\n"
            "        root = '/'\n"
            "        rest = s[1:]\n"
            "    else:\n"
            "        rest = s\n"
            "    stack: List[str] = []\n"
            "    for seg in rest.split('/'):\n"
            "        if not seg or seg == '.':\n"
            "            continue\n"
            "        if seg == '..':\n"
            "            if stack and stack[-1] != '..':\n"
            "                stack.pop()\n"
            "            elif not root:\n"
            "                stack.append('..')\n"
            "        else:\n"
            "            stack.append(seg)\n"
            "    joined = '/'.join(stack)\n"
            "    if root:\n"
            "        return root + joined\n"
            "    return joined or '.'\n"
        ),
    ),
    _mk_fe(
        "cli_glob_double_star_matcher",
        "cli_automation",
        "Gitignore / CLI Glob Matcher Supporting `?`, `*`, and `**`",
        "Implement `glob_match_path(pattern: str, path: str) -> bool` supporting single-segment `*` (matches anything except `/`), `?` (single non-`/` char), and recursive `**` (matches zero or more path segments!).",
        "glob_match_path",
        [
            "assert glob_match_path('src/**/*.py', 'src/a/b/main.py') is True",
            "assert glob_match_path('src/**/*.py', 'src/main.py') is True",
            "assert glob_match_path('src/*.py', 'src/a/main.py') is False",
            "assert glob_match_path('docs/v?.md', 'docs/v2.md') is True",
        ],
        (
            "1. Translating the entire glob pattern naively to regex often breaks `src/**/foo` when matching zero directories (`src/foo`)!\n"
            "2. Split both normalized pattern and path into `/` segments and memoize DP `match_seg(pi, si)`: if `pat[pi] == '**'`, match either 0 segments `match_seg(pi + 1, si)` OR consume 1 path segment `match_seg(pi, si + 1)`; otherwise match single segment via compiled wildcard regex (`fnmatch`-style on non-`/` chars).\n"
            "3. Handle trailing `**` and empty paths cleanly.\n"
            "4. Complexity: O(|P| * |S|) DP time and space."
        ),
        (
            "import re\n"
            "from functools import lru_cache\n\n\n"
            "def glob_match_path(pattern: str, path: str) -> bool:\n"
            '    """Match POSIX-normalized path against glob pattern supporting *, ?, and **."""\n'
            "    p_segs = [x for x in pattern.replace('\\\\', '/').split('/') if x]\n"
            "    s_segs = [x for x in path.replace('\\\\', '/').split('/') if x]\n\n"
            "    def seg_ok(pat: str, val: str) -> bool:\n"
            "        parts = []\n"
            "        for ch in pat:\n"
            "            if ch == '*':\n"
            "                parts.append('.*')\n"
            "            elif ch == '?':\n"
            "                parts.append('.')\n"
            "            else:\n"
            "                parts.append(re.escape(ch))\n"
            "        return re.fullmatch(''.join(parts), val) is not None\n\n"
            "    @lru_cache(maxsize=None)\n"
            "    def dp(pi: int, si: int) -> bool:\n"
            "        if pi == len(p_segs):\n"
            "            return si == len(s_segs)\n"
            "        if p_segs[pi] == '**':\n"
            "            return dp(pi + 1, si) or (si < len(s_segs) and dp(pi, si + 1))\n"
            "        if si == len(s_segs):\n"
            "            return False\n"
            "        return seg_ok(p_segs[pi], s_segs[si]) and dp(pi + 1, si + 1)\n\n"
            "    return dp(0, 0)\n"
        ),
    ),
    _mk_fe(
        "cli_semver_range_matcher",
        "cli_automation",
        "SemVer `^` / `~` / Comparator Solver: Pick Highest Satisfying Version",
        "Given available semantic version strings `versions: list[str]` (`MAJOR.MINOR.PATCH`) and a space-separated constraint spec (supporting `>=`, `<=`, `>`, `<`, `=`, `^x.y.z` caret, `~x.y.z` tilde), return the highest matching version string or `None`.",
        "select_highest_semver",
        [
            "assert select_highest_semver(['1.2.0', '1.5.3', '2.0.0'], '^1.2.0') == '1.5.3'",
            "assert select_highest_semver(['1.2.1', '1.2.9', '1.3.0'], '~1.2.0') == '1.2.9'",
            "assert select_highest_semver(['0.2.3', '0.2.9', '0.3.0'], '^0.2.3') == '0.2.9'",
            "assert select_highest_semver(['1.0.0', '2.0.0'], '>=1.5.0 <2.0.0') is None",
        ],
        (
            "1. Parse `MAJOR.MINOR.PATCH` into 3-int tuples for exact lexicographical ordering.\n"
            "2. Expand `~M.m.p` -> `>=M.m.p <M.(m+1).0`, and `^M.m.p` following npm SemVer zero-major nuance: if `M > 0` upper is `(M+1, 0, 0)`; if `M == 0 and m > 0` upper is `(0, m+1, 0)`; else `(0, 0, p+1)`!\n"
            "3. Evaluate all space-separated predicates against each candidate version and return the maximum tuple.\n"
            "4. Complexity: O(V * C + V log V) time and O(V) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n"
            "Ver = Tuple[int, int, int]\n\n\n"
            "def select_highest_semver(versions: List[str], spec: str) -> Optional[str]:\n"
            '    """Return highest semantic version matching comparator/^/~ constraints."""\n'
            "    def parse(v: str) -> Ver:\n"
            "        a, b, c = (int(x) for x in v.lstrip('v').split('.'))\n"
            "        return (a, b, c)\n\n"
            "    def make_checks(clause: str) -> List[Tuple[str, Ver]]:\n"
            "        if clause.startswith('^'):\n"
            "            M, m, p = parse(clause[1:])\n"
            "            hi = (M + 1, 0, 0) if M > 0 else ((0, m + 1, 0) if m > 0 else (0, 0, p + 1))\n"
            "            return [('>=', (M, m, p)), ('<', hi)]\n"
            "        if clause.startswith('~'):\n"
            "            M, m, p = parse(clause[1:])\n"
            "            return [('>=', (M, m, p)), ('<', (M, m + 1, 0))]\n"
            "        for op in ('>=', '<=', '>', '<', '='):\n"
            "            if clause.startswith(op):\n"
            "                return [(op, parse(clause[len(op):]))]\n"
            "        return [('=', parse(clause))]\n\n"
            "    checks: List[Tuple[str, Ver]] = []\n"
            "    for tok in spec.split():\n"
            "        checks.extend(make_checks(tok))\n\n"
            "    best: Optional[Tuple[Ver, str]] = None\n"
            "    for raw in versions:\n"
            "        vt = parse(raw)\n"
            "        ok = True\n"
            "        for op, rhs in checks:\n"
            "            if op == '>=' and not (vt >= rhs): ok = False\n"
            "            elif op == '<=' and not (vt <= rhs): ok = False\n"
            "            elif op == '>' and not (vt > rhs): ok = False\n"
            "            elif op == '<' and not (vt < rhs): ok = False\n"
            "            elif op == '=' and not (vt == rhs): ok = False\n"
            "        if ok and (best is None or vt > best[0]):\n"
            "            best = (vt, raw)\n"
            "    return best[1] if best else None\n"
        ),
    ),
    _mk_fe(
        "cli_rfc4180_csv_parser",
        "cli_automation",
        "RFC-4180 Streaming CSV Row Parser (Escaped Quotes `\"\"` & Embedded Commas/Newlines)",
        "Implement a strict character-state-machine `parse_rfc4180_csv(text: str) -> list[list[str]]` handling quoted fields containing commas, embedded `\\n`, and doubled quote escapes `\"\"`, ignoring trailing CRLF/LF cleanly.",
        "parse_rfc4180_csv",
        [
            "assert parse_rfc4180_csv('a,\"b,c\",\"d\"\"e\"\\n1,2,3') == [['a', 'b,c', 'd\"e'], ['1', '2', '3']]",
            "assert parse_rfc4180_csv('\"line1\\nline2\",x') == [['line1\\nline2', 'x']]",
            "assert parse_rfc4180_csv('') == []",
            "assert parse_rfc4180_csv('a,b\\r\\n1,') == [['a', 'b'], ['1', '']]",
        ],
        (
            "1. Splitting on `\\n` or `,` breaks quoted multiline cells! Walk characters tracking `in_quotes` boolean.\n"
            "2. Inside quotes, `\"\"` emits one literal `\"` and advances by 2; a single `\"` exits quote mode.\n"
            "3. Outside quotes, `\\r` is ignored before `\\n`, `,` commits the current field, and `\\n` or EOF commits the final field/row (avoiding an extra blank trailing row after trailing newline).\n"
            "4. Complexity: O(N) time and O(N) output space."
        ),
        (
            "from typing import List\n\n\n"
            "def parse_rfc4180_csv(text: str) -> List[List[str]]:\n"
            '    """Parse RFC-4180 CSV supporting quoted commas, embedded newlines, and doubled quotes."""\n'
            "    if not text:\n"
            "        return []\n"
            "    rows: List[List[str]] = []\n"
            "    row: List[str] = []\n"
            "    field: List[str] = []\n"
            "    in_q = False\n"
            "    i = 0\n"
            "    n = len(text)\n"
            "    while i < n:\n"
            "        ch = text[i]\n"
            "        if in_q:\n"
            "            if ch == '\"':\n"
            "                if i + 1 < n and text[i + 1] == '\"':\n"
            "                    field.append('\"')\n"
            "                    i += 2\n"
            "                    continue\n"
            "                in_q = False\n"
            "            else:\n"
            "                field.append(ch)\n"
            "        else:\n"
            "            if ch == '\"' and not field:\n"
            "                in_q = True\n"
            "            elif ch == ',':\n"
            "                row.append(''.join(field))\n"
            "                field.clear()\n"
            "            elif ch == '\\r':\n"
            "                pass\n"
            "            elif ch == '\\n':\n"
            "                row.append(''.join(field))\n"
            "                rows.append(row)\n"
            "                row = []\n"
            "                field.clear()\n"
            "            else:\n"
            "                field.append(ch)\n"
            "        i += 1\n"
            "    if field or row:\n"
            "        row.append(''.join(field))\n"
            "        rows.append(row)\n"
            "    return rows\n"
        ),
    ),
    _mk_fe(
        "cli_unified_diff_hunk_applier",
        "cli_automation",
        "Unified Diff Hunk Patcher (Validate Context Lines & Apply Add/Remove Edits)",
        "Given original `lines: list[str]` and unified diff hunk lines `hunk_body: list[str]` starting at 1-based `orig_start: int` (lines prefixed `' '` context, `'-'` delete, `'+'` insert), verify every context and deleted line matches `lines` sequentially and return `(ok, patched_lines)` (returning `(False, lines)` if context mismatches).",
        "apply_unified_hunk",
        [
            "assert apply_unified_hunk(['a','b','c','d'], 2, [' b','-c','+X',' d']) == (True, ['a','b','X','d'])",
            "assert apply_unified_hunk(['a','b','c'], 1, [' a','-WRONG']) == (False, ['a','b','c'])",
            "assert apply_unified_hunk([], 1, ['+first']) == (True, ['first'])",
            "assert apply_unified_hunk(['x'], 1, ['-x']) == (True, [])",
        ],
        (
            "1. Unified diff patches fail cleanly rather than corrupting files if context/removal lines drift from the target buffer.\n"
            "2. Start cursor at `pos = max(0, orig_start - 1)` copying `lines[:pos]`, then walk `hunk_body`: `' '` and `'-'` must verify `pos < len(lines)` and `lines[pos] == text`; `'+'` emits `text` without advancing `pos`.\n"
            "3. Append untouched tail `lines[pos:]` on success, or return `(False, list(lines))` on mismatch.\n"
            "4. Complexity: O(N + H) time and O(N + H) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def apply_unified_hunk(\n"
            "    lines: List[str],\n"
            "    orig_start: int,\n"
            "    hunk_body: List[str],\n"
            ") -> Tuple[bool, List[str]]:\n"
            '    """Verify context lines and apply one unified-diff hunk atomically."""\n'
            "    pos = max(0, orig_start - 1)\n"
            "    if pos > len(lines):\n"
            "        return (False, list(lines))\n"
            "    out = list(lines[:pos])\n"
            "    for hl in hunk_body:\n"
            "        if not hl:\n"
            "            return (False, list(lines))\n"
            "        op, body = hl[0], hl[1:]\n"
            "        if op == ' ':\n"
            "            if pos >= len(lines) or lines[pos] != body:\n"
            "                return (False, list(lines))\n"
            "            out.append(body)\n"
            "            pos += 1\n"
            "        elif op == '-':\n"
            "            if pos >= len(lines) or lines[pos] != body:\n"
            "                return (False, list(lines))\n"
            "            pos += 1\n"
            "        elif op == '+':\n"
            "            out.append(body)\n"
            "        else:\n"
            "            return (False, list(lines))\n"
            "    out.extend(lines[pos:])\n"
            "    return (True, out)\n"
        ),
    ),
    _mk_fe(
        "cli_ansi_strip_and_table_align",
        "cli_automation",
        "Terminal UI Table Formatter Ignoring ANSI Escape Width",
        "Implement `render_ansi_table(headers: list[str], rows: list[list[str]]) -> str` padding columns cleanly to the maximum VISIBLE width (ignoring ANSI CSI codes like `\\x1b[32m...\\x1b[0m` when measuring column widths!), separated by `' | '`.",
        "render_ansi_table",
        [
            "tbl = render_ansi_table(['Name', 'Status'], [['api', '\\x1b[32mOK\\x1b[0m'], ['worker', 'FAIL']]); lines = tbl.splitlines(); assert len(lines) == 3 and lines[0].endswith('Status')",
            "assert render_ansi_table(['A'], [['1']]) == 'A\\n1'",
            "assert render_ansi_table([], []) == ''",
            "tbl = render_ansi_table(['K', 'V'], [['\\x1b[31mx\\x1b[0m', 'y']]); assert len(tbl.splitlines()[0]) == 5",
        ],
        (
            "1. Naive `len(cell)` counts invisible ANSI SGR escape sequences (`\\x1b[32m`), misaligning terminal tables whenever color tags appear!\n"
            "2. Strip `\\x1b\\[[0-9;]*m` strictly for width measurement (`vis_len`), compute per-column `max(vis_len)`, and append `' ' * (col_w - vis_len(cell))` while keeping raw ANSI codes intact (and omitting trailing padding on the final column).\n"
            "3. Handle empty headers and empty row sets cleanly.\n"
            "4. Complexity: O(R * C * L) time and O(R * C * L) space."
        ),
        (
            "import re\n"
            "from typing import List\n\n\n"
            "def render_ansi_table(headers: List[str], rows: List[List[str]]) -> str:\n"
            '    """Format padded terminal table aligning strictly by ANSI-stripped visible widths."""\n'
            "    if not headers:\n"
            "        return ''\n"
            "    ansi_re = re.compile(r'\\x1b\\[[0-9;]*m')\n"
            "    def vlen(s: str) -> int:\n"
            "        return len(ansi_re.sub('', s))\n\n"
            "    all_rows = [headers] + rows\n"
            "    ncols = len(headers)\n"
            "    widths = [max((vlen(r[c]) if c < len(r) else 0) for r in all_rows) for c in range(ncols)]\n"
            "    lines: List[str] = []\n"
            "    for r in all_rows:\n"
            "        cols: List[str] = []\n"
            "        for c in range(ncols):\n"
            "            cell = r[c] if c < len(r) else ''\n"
            "            if c == ncols - 1:\n"
            "                cols.append(cell)\n"
            "            else:\n"
            "                cols.append(cell + ' ' * (widths[c] - vlen(cell)))\n"
            "        lines.append(' | '.join(cols))\n"
            "    return '\\n'.join(lines)\n"
        ),
    ),
    _mk_fe(
        "cli_getopt_flag_parser",
        "cli_automation",
        "GNU/POSIX CLI Flag Parser Supporting `-abc`, `--key=val`, `--`, and Positional Args",
        "Given `argv: list[str]`, `value_flags: set[str]` (flags taking an argument, e.g. `{'-o', '--out'}`), and `bool_flags: set[str]` (e.g. `{'-v', '-f', '--verbose'}`), parse into `({'flags': dict, 'positionals': list})` expanding bundled short booleans (`-vf`), `--key=val`, and `--` end-of-options sentinel.",
        "parse_cli_argv",
        [
            "assert parse_cli_argv(['-vf', '--out=a.txt', '--', '-literal'], {'--out'}, {'-v','-f'}) == {'flags':{'-v':True,'-f':True,'--out':'a.txt'}, 'positionals':['-literal']}",
            "assert parse_cli_argv(['-o', 'file.py', 'pos'], {'-o'}, set()) == {'flags':{'-o':'file.py'}, 'positionals':['pos']}",
            "assert parse_cli_argv([], set(), set()) == {'flags':{}, 'positionals':[]}",
            "assert parse_cli_argv(['a', 'b'], set(), set()) == {'flags':{}, 'positionals':['a','b']}",
        ],
        (
            "1. Once `'--'` is encountered, every remaining element enters `positionals` literally (even tokens starting with `'-'`).\n"
            "2. Split `'--key=val'` on `'='`, consume the next argv token for `--key` / `-o` in `value_flags`, and expand bundled short flags `-vf` into `['-v', '-f']`.\n"
            "3. Handle empty argv lists and positional-only commands cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import Any, Dict, List, Set\n\n\n"
            "def parse_cli_argv(\n"
            "    argv: List[str],\n"
            "    value_flags: Set[str],\n"
            "    bool_flags: Set[str],\n"
            ") -> Dict[str, Any]:\n"
            '    """Parse CLI argv supporting short bundles, --k=v, value flags, and -- sentinel."""\n'
            "    flags: Dict[str, Any] = {}\n"
            "    pos: List[str] = []\n"
            "    i = 0\n"
            "    while i < len(argv):\n"
            "        tok = argv[i]\n"
            "        if tok == '--':\n"
            "            pos.extend(argv[i + 1:])\n"
            "            break\n"
            "        if tok.startswith('--') and '=' in tok:\n"
            "            k, _, v = tok.partition('=')\n"
            "            flags[k] = v\n"
            "        elif tok in value_flags and i + 1 < len(argv):\n"
            "            flags[tok] = argv[i + 1]\n"
            "            i += 1\n"
            "        elif tok in bool_flags:\n"
            "            flags[tok] = True\n"
            "        elif tok.startswith('-') and not tok.startswith('--') and len(tok) > 2:\n"
            "            for ch in tok[1:]:\n"
            "                flags[f'-{ch}'] = True\n"
            "        else:\n"
            "            pos.append(tok)\n"
            "        i += 1\n"
            "    return {'flags': flags, 'positionals': pos}\n"
        ),
    ),
    _mk_fe(
        "cli_ini_section_parser",
        "cli_automation",
        "INI / Config File Parser (Comments, `[sections]`, Quoted Values & Escapes)",
        "Parse INI configuration text ignoring blank lines and `#`/`;` comment lines, grouping `[section]` keys (defaulting top-level keys to `'DEFAULT'`), stripping optional surrounding `'...'`/`\"...\"` quotes, and returning `{section: {key: val}}`.",
        "parse_ini_text",
        [
            "txt = 'a = 1\\n[db]\\n; comment\\nhost = \"localhost\"\\nport = 5432'; assert parse_ini_text(txt) == {'DEFAULT':{'a':'1'},'db':{'host':'localhost','port':'5432'}}",
            "assert parse_ini_text('') == {}",
            "assert parse_ini_text('[empty]\\n# note') == {'empty': {}}",
            "assert parse_ini_text('[s]\\nk = a=b=c') == {'s': {'k': 'a=b=c'}}",
        ],
        (
            "1. Track active section name (`'DEFAULT'`), updating on `[section]` headers while recording empty sections explicitly.\n"
            "2. Split key-value lines on the FIRST `'='` (`partition('=')`) so values containing `'='` (like base64 or DSNs) remain intact!\n"
            "3. Strip balanced matching single or double quotes around values cleanly.\n"
            "4. Complexity: O(N) time and O(N) config dict space."
        ),
        (
            "from typing import Dict\n\n\n"
            "def parse_ini_text(text: str) -> Dict[str, Dict[str, str]]:\n"
            '    """Parse INI config sections and key=value pairs stripping matching quotes."""\n'
            "    out: Dict[str, Dict[str, str]] = {}\n"
            "    sec = 'DEFAULT'\n"
            "    for raw in text.splitlines():\n"
            "        line = raw.strip()\n"
            "        if not line or line.startswith(('#', ';')):\n"
            "            continue\n"
            "        if line.startswith('[') and line.endswith(']'):\n"
            "            sec = line[1:-1].strip()\n"
            "            out.setdefault(sec, {})\n"
            "        elif '=' in line:\n"
            "            k, _, v = line.partition('=')\n"
            "            val = v.strip()\n"
            "            if len(val) >= 2 and val[0] == val[-1] and val[0] in ('\"', \"'\"):\n"
            "                val = val[1:-1]\n"
            "            out.setdefault(sec, {})[k.strip()] = val\n"
            "    return out\n"
        ),
    ),
    _mk_fe(
        "cli_logfmt_structured_parser",
        "cli_automation",
        "Logfmt Structured Log Parser (`key=val key=\"quoted space\"`)",
        "Parse a logfmt structured log line into `{key: val}` handling unquoted values, double-quoted values containing spaces and `\\\"` escapes, and bare boolean keys (e.g. `retry` -> `'true'`).",
        "parse_logfmt_line",
        [
            "assert parse_logfmt_line('level=info msg=\"request ok\" ms=12 dry_run') == {'level':'info','msg':'request ok','ms':'12','dry_run':'true'}",
            "assert parse_logfmt_line('msg=\"say \\\\\"hi\\\\\"\"') == {'msg':'say \"hi\"'}",
            "assert parse_logfmt_line('   ') == {}",
            "assert parse_logfmt_line('k=') == {'k': ''}",
        ],
        (
            "1. Scan characters skipping whitespace delimiters outside quotes.\n"
            "2. Read key until `'='` or whitespace (bare flag -> `'true'`); after `'='`, if next char is `'\"'`, consume until unescaped `'\"'` decoding `\\\"` and `\\\\`, otherwise consume until whitespace.\n"
            "3. Handle empty values `k=` and blank lines cleanly.\n"
            "4. Complexity: O(L) single-pass lexer time and O(L) space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def parse_logfmt_line(line: str) -> Dict[str, str]:\n"
            '    """Parse logfmt key=value and quoted-string log fields."""\n'
            "    out: Dict[str, str] = {}\n"
            "    i = 0\n"
            "    n = len(line)\n"
            "    while i < n:\n"
            "        while i < n and line[i].isspace():\n"
            "            i += 1\n"
            "        if i >= n:\n"
            "            break\n"
            "        k_start = i\n"
            "        while i < n and line[i] not in '= \\t':\n"
            "            i += 1\n"
            "        key = line[k_start:i]\n"
            "        if i >= n or line[i] != '=':\n"
            "            out[key] = 'true'\n"
            "            continue\n"
            "        i += 1\n"
            "        if i < n and line[i] == '\"':\n"
            "            i += 1\n"
            "            buf: List[str] = []\n"
            "            while i < n and line[i] != '\"':\n"
            "                if line[i] == '\\\\' and i + 1 < n:\n"
            "                    buf.append(line[i + 1])\n"
            "                    i += 2\n"
            "                else:\n"
            "                    buf.append(line[i])\n"
            "                    i += 1\n"
            "            i += 1\n"
            "            out[key] = ''.join(buf)\n"
            "        else:\n"
            "            v_start = i\n"
            "            while i < n and not line[i].isspace():\n"
            "                i += 1\n"
            "            out[key] = line[v_start:i]\n"
            "    return out\n"
        ),
    ),
    _mk_fe(
        "cli_ps_dotenv_parser",
        "cli_automation",
        "`.env` Loader: Strip `export `, Inline `#` Comments & Expand `${VAR}`",
        "Parse `.env` file contents supporting optional `export ` prefix, blank/comment lines, single-quoted literals (no comment stripping or `${VAR}` expansion inside `'...'`), double-quoted strings with `${VAR}` expansion from earlier parsed vars, and unquoted inline `#` comments.",
        "parse_dotenv_text",
        [
            "txt = 'HOST=localhost\\nexport PORT=8080\\nURL=\"http://${HOST}:${PORT}\" # note\\nRAW=\\'${HOST}\\''; assert parse_dotenv_text(txt) == {'HOST':'localhost','PORT':'8080','URL':'http://localhost:8080','RAW':'${HOST}'}",
            "assert parse_dotenv_text('') == {}",
            "assert parse_dotenv_text('# only comment\\nFOO=bar # inline') == {'FOO': 'bar'}",
            "assert parse_dotenv_text('MISSING=\"${NOPE}\"') == {'MISSING': ''}",
        ],
        (
            "1. Strip optional leading `'export '` before splitting `KEY=VALUE` on the first `'='`.\n"
            "2. Single quotes keep content verbatim (`RAW='${HOST}'`); double quotes strip matching outer quotes and expand `${VAR}` from `env` dict; unquoted values strip trailing `# comment` before expanding `${VAR}`.\n"
            "3. Missing `${VAR}` references expand safely to `''`.\n"
            "4. Complexity: O(N) time and O(N) env map space."
        ),
        (
            "import re\n"
            "from typing import Dict\n\n\n"
            "def parse_dotenv_text(text: str) -> Dict[str, str]:\n"
            '    """Parse .env lines with export prefix, quotes, comments, and ${VAR} expansion."""\n'
            "    env: Dict[str, str] = {}\n"
            "    def expand(s: str) -> str:\n"
            "        return re.sub(r'\\$\\{([A-Za-z_][A-Za-z0-9_]*)\\}', lambda m: env.get(m.group(1), ''), s)\n\n"
            "    for raw in text.splitlines():\n"
            "        line = raw.strip()\n"
            "        if not line or line.startswith('#'):\n"
            "            continue\n"
            "        if line.startswith('export '):\n"
            "            line = line[7:].lstrip()\n"
            "        if '=' not in line:\n"
            "            continue\n"
            "        k, _, rest = line.partition('=')\n"
            "        v = rest.strip()\n"
            "        if v.startswith(\"'\"):\n"
            "            end = v.find(\"'\", 1)\n"
            "            val = v[1:end] if end != -1 else v[1:]\n"
            "        elif v.startswith('\"'):\n"
            "            end = v.find('\"', 1)\n"
            "            inner = v[1:end] if end != -1 else v[1:]\n"
            "            val = expand(inner)\n"
            "        else:\n"
            "            if ' #' in v:\n"
            "                v = v.split(' #', 1)[0].strip()\n"
            "            val = expand(v)\n"
            "        env[k.strip()] = val\n"
            "    return env\n"
        ),
    ),
    _mk_fe(
        "cli_exit_code_pipeline_status",
        "cli_automation",
        "Shell Pipeline vs PowerShell `pipefail` Exit-Code Aggregator",
        "Given exit codes of commands in a pipeline `codes: list[int]`, implement `evaluate_pipeline_exit(codes, pipefail=True, negate=False)`: with `pipefail=True`, pipeline status is the LAST non-zero exit code (or `0` if all `0`); with `pipefail=False`, it is `codes[-1]`; finally `negate=True` maps `0 -> 1` and non-zero `-> 0`.",
        "evaluate_pipeline_exit",
        [
            "assert evaluate_pipeline_exit([0, 2, 0], pipefail=True) == 2",
            "assert evaluate_pipeline_exit([0, 2, 0], pipefail=False) == 0",
            "assert evaluate_pipeline_exit([0, 2, 5], pipefail=True, negate=True) == 0",
            "assert evaluate_pipeline_exit([], pipefail=True, negate=True) == 1",
        ],
        (
            "1. Standard shell pipelines mask upstream failures (`grep | head` returns `0` unless `set -o pipefail` is active!).\n"
            "2. With `pipefail=True`, scan right-to-left for the rightmost non-zero exit code (defaulting to `0` on empty or all-zero pipelines).\n"
            "3. Apply POSIX `!` negation (`1 if code == 0 else 0`) at the end.\n"
            "4. Complexity: O(N) time and O(1) space."
        ),
        (
            "from typing import List\n\n\n"
            "def evaluate_pipeline_exit(codes: List[int], pipefail: bool = True, negate: bool = False) -> int:\n"
            '    """Compute pipeline exit status under POSIX/pipefail and ! negation semantics."""\n'
            "    if not codes:\n"
            "        st = 0\n"
            "    elif pipefail:\n"
            "        st = 0\n"
            "        for c in codes:\n"
            "            if c != 0:\n"
            "                st = c\n"
            "    else:\n"
            "        st = codes[-1]\n"
            "    return (1 if st == 0 else 0) if negate else st\n"
        ),
    ),
    _mk_fe(
        "cli_progress_bar_eta_formatter",
        "cli_automation",
        "CLI Progress Bar Renderer with Rate & ETA Formatting",
        "Implement `render_progress_line(done: int, total: int, elapsed_sec: float, bar_width: int = 20) -> str` producing `'[####----] 50.0% (10/20, eta 10s)'` (using `'#'` for filled and `'-'` for empty, clamping `done` to `[0, total]`, `'done'` when `done == total`, `'?'` if `done == 0` or `elapsed_sec <= 0`).",
        "render_progress_line",
        [
            "assert render_progress_line(10, 20, 10.0, 10) == '[#####-----] 50.0% (10/20, eta 10s)'",
            "assert render_progress_line(20, 20, 5.0, 10) == '[##########] 100.0% (20/20, eta done)'",
            "assert render_progress_line(0, 10, 2.0, 10) == '[----------] 0.0% (0/10, eta ?)'",
            "assert render_progress_line(0, 0, 0.0, 4) == '[####] 100.0% (0/0, eta done)'",
        ],
        (
            "1. Guard `total <= 0` as already 100% done cleanly so division by zero never occurs on empty batch jobs.\n"
            "2. Compute `filled = int(round(frac * bar_width))` and remaining `eta = round((total - d) / rate)` seconds when `d > 0 and elapsed_sec > 0`.\n"
            "3. Format deterministic fixed-width ASCII bar for Windows/POSIX terminals without Unicode box-drawing ambiguity.\n"
            "4. Complexity: O(bar_width) time and space."
        ),
        (
            "def render_progress_line(done: int, total: int, elapsed_sec: float, bar_width: int = 20) -> str:\n"
            '    """Render deterministic ASCII CLI progress bar with completion % and ETA."""\n'
            "    if total <= 0:\n"
            "        return f\"[{'#' * bar_width}] 100.0% (0/0, eta done)\"\n"
            "    d = min(total, max(0, done))\n"
            "    frac = d / total\n"
            "    filled = round(frac * bar_width)\n"
            "    bar = '#' * filled + '-' * (bar_width - filled)\n"
            "    if d == total:\n"
            "        eta = 'done'\n"
            "    elif d == 0 or elapsed_sec <= 0.0:\n"
            "        eta = '?'\n"
            "    else:\n"
            "        rem_s = round((total - d) * (elapsed_sec / d))\n"
            "        eta = f'{rem_s}s'\n"
            "    return f'[{bar}] {frac * 100.0:.1f}% ({d}/{total}, eta {eta})'\n"
        ),
    ),
    _mk_fe(
        "cli_text_wrap_preserve_indent",
        "cli_automation",
        "CLI Help Formatter: Word-Wrap Paragraph Preserving Hanging Indentation",
        "Implement `wrap_cli_paragraph(text: str, width: int, indent: int = 2) -> list[str]` wrapping words greedily to `<= width` characters while indenting every output line by `' ' * indent` (never splitting single words longer than `width - indent`).",
        "wrap_cli_paragraph",
        [
            "assert wrap_cli_paragraph('hello world from cli tool', 14, 2) == ['  hello world', '  from cli', '  tool']",
            "assert wrap_cli_paragraph('superlongword ok', 10, 2) == ['  superlongword', '  ok']",
            "assert wrap_cli_paragraph('', 20, 2) == []",
            "assert wrap_cli_paragraph('   one  ', 10, 0) == ['one']",
        ],
        (
            "1. Split input on whitespace into tokens; return `[]` immediately on empty text.\n"
            "2. Maintain current line prefix `' ' * indent`: append `' ' + word` while `len(cur) + 1 + len(word) <= width`, else flush `cur` and begin a fresh indented line with `word`.\n"
            "3. Oversized single words occupy their own indented line cleanly without infinite wrapping loops.\n"
            "4. Complexity: O(N) time and O(N) output list space."
        ),
        (
            "from typing import List\n\n\n"
            "def wrap_cli_paragraph(text: str, width: int, indent: int = 2) -> List[str]:\n"
            '    """Greedily word-wrap text into lines <= width preserving fixed left indent."""\n'
            "    words = text.split()\n"
            "    if not words:\n"
            "        return []\n"
            "    pad = ' ' * max(0, indent)\n"
            "    lines: List[str] = []\n"
            "    cur = pad + words[0]\n"
            "    for w in words[1:]:\n"
            "        if len(cur) + 1 + len(w) <= width:\n"
            "            cur += ' ' + w\n"
            "        else:\n"
            "            lines.append(cur)\n"
            "            cur = pad + w\n"
            "    lines.append(cur)\n"
            "    return lines\n"
        ),
    ),
    _mk_fe(
        "cli_git_status_porcelain_parser",
        "cli_automation",
        "Git `status --porcelain=v1` Parser (Staged, Unstaged, Untracked, Renamed)",
        "Parse lines of `git status --porcelain=v1` (`XY path` or `XY old -> new`) into `{'staged': list, 'unstaged': list, 'untracked': list}` (using destination path for renames `R `, sorted in each bucket).",
        "parse_git_porcelain",
        [
            "lines = ['M  src/a.py', ' M src/b.py', 'MM src/c.py', '?? new.txt', 'R  old.py -> moved.py']; assert parse_git_porcelain(lines) == {'staged':['moved.py','src/a.py','src/c.py'],'unstaged':['src/b.py','src/c.py'],'untracked':['new.txt']}",
            "assert parse_git_porcelain([]) == {'staged':[],'unstaged':[],'untracked':[]}",
            "assert parse_git_porcelain(['?? \"with space.txt\"']) == {'staged':[],'unstaged':[],'untracked':['\"with space.txt\"']}",
            "assert parse_git_porcelain(['D  gone.py']) == {'staged':['gone.py'],'unstaged':[],'untracked':[]}",
        ],
        (
            "1. In Git `porcelain=v1`, column 0 (`X`) is index/staged state and column 1 (`Y`) is worktree/unstaged state, followed by `' '` at column 2 and file path at `line[3:]`.\n"
            "2. `'??'` denotes untracked files; `'MM'` sets BOTH staged and unstaged! For renames/copies (`X in ('R', 'C')` with `' -> '`), extract destination `path.split(' -> ', 1)[1]`.\n"
            "3. Guard short malformed lines and sort all three buckets cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def parse_git_porcelain(lines: List[str]) -> Dict[str, List[str]]:\n"
            '    """Parse git status --porcelain=v1 lines into staged/unstaged/untracked lists."""\n'
            "    staged: List[str] = []\n"
            "    unstaged: List[str] = []\n"
            "    untracked: List[str] = []\n"
            "    for raw in lines:\n"
            "        if len(raw) < 4:\n"
            "            continue\n"
            "        x, y, path = raw[0], raw[1], raw[3:]\n"
            "        if x in ('R', 'C') and ' -> ' in path:\n"
            "            path = path.split(' -> ', 1)[1]\n"
            "        if x == '?' and y == '?':\n"
            "            untracked.append(path)\n"
            "        else:\n"
            "            if x != ' ':\n"
            "                staged.append(path)\n"
            "            if y != ' ':\n"
            "                unstaged.append(path)\n"
            "    return {'staged': sorted(staged), 'unstaged': sorted(unstaged), 'untracked': sorted(untracked)}\n"
        ),
    ),
    _mk_fe(
        "cli_utf8_bom_and_crlf_normalizer",
        "cli_automation",
        "Cross-Platform File Normalization: Strip UTF-8 BOM & Convert CRLF/CR -> LF",
        "Given raw file bytes `data: bytes`, detect/strip UTF-8 BOM (`b'\\xef\\xbb\\xbf'`), decode UTF-8 strictly (raising `ValueError` or returning `(False, '')` on invalid UTF-8), normalize `\\r\\n` and lone `\\r` to `\\n`, and return `(True, normalized_str, had_bom, crlf_count)`.",
        "normalize_text_bytes",
        [
            "assert normalize_text_bytes(b'\\xef\\xbb\\xbfa\\r\\nb\\r\\n') == (True, 'a\\nb\\n', True, 2)",
            "assert normalize_text_bytes(b'\\xff\\xfe') == (False, '', False, 0)",
            "assert normalize_text_bytes(b'unix\\nonly') == (True, 'unix\\nonly', False, 0)",
            "assert normalize_text_bytes(b'') == (True, '', False, 0)",
        ],
        (
            "1. PowerShell 5.1 `Out-File -Encoding utf8` silently writes a UTF-8 BOM (`EF BB BF`) that breaks JSON/shebang/Python parsers unless stripped!\n"
            "2. Check `data.startswith(b'\\xef\\xbb\\xbf')`, decode remaining bytes strictly catching `UnicodeDecodeError`, count `\\r\\n` pairs, and normalize `\\r\\n` and standalone `\\r` -> `\\n`.\n"
            "3. Handle empty byte strings cleanly.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def normalize_text_bytes(data: bytes) -> Tuple[bool, str, bool, int]:\n"
            '    """Strip UTF-8 BOM, decode strictly, and normalize CRLF/CR newlines to LF."""\n'
            "    bom = data.startswith(b'\\xef\\xbb\\xbf')\n"
            "    payload = data[3:] if bom else data\n"
            "    try:\n"
            "        txt = payload.decode('utf-8')\n"
            "    except UnicodeDecodeError:\n"
            "        return (False, '', bom, 0)\n"
            "    crlf = txt.count('\\r\\n')\n"
            "    norm = txt.replace('\\r\\n', '\\n').replace('\\r', '\\n')\n"
            "    return (True, norm, bom, crlf)\n"
        ),
    ),
    _mk_fe(
        "cli_windows_cmd_path_splitter",
        "cli_automation",
        "Windows PATH Environment Deduplicator Preserving First-Seen Precedence",
        "Given a semicolon-delimited Windows `PATH` string `path_env: str` (or POSIX `sep=':'`), split entries, trim whitespace and trailing slashes (keeping `'C:\\\\'` root slash intact!), and deduplicate case-insensitively on Windows (`case_insensitive=True`) preserving first-seen precedence.",
        "dedup_path_env",
        [
            "assert dedup_path_env('C:\\\\Python313\\\\;C:\\\\Tools;c:\\\\python313;;C:\\\\') == 'C:\\\\Python313;C:\\\\Tools;C:\\\\'",
            "assert dedup_path_env('/usr/bin:/bin:/usr/bin/', sep=':', case_insensitive=False) == '/usr/bin:/bin'",
            "assert dedup_path_env('') == ''",
            "assert dedup_path_env('  ; ; ') == ''",
        ],
        (
            "1. PATH deduplication MUST preserve first-seen order because earlier directories shadow later executables!\n"
            "2. Strip trailing separator EXCEPT for drive roots (`C:\\`) and POSIX `/` (`len > 3` on drive root or `len > 1` on `/`).\n"
            "3. Track `seen` using lowercase keys when `case_insensitive=True` while emitting original canonical casing.\n"
            "4. Complexity: O(N) time and O(N) space."
        ),
        (
            "from typing import List, Set\n\n\n"
            "def dedup_path_env(path_env: str, sep: str = ';', case_insensitive: bool = True) -> str:\n"
            '    """Deduplicate PATH segments preserving first-seen precedence and root slashes."""\n'
            "    seen: Set[str] = set()\n"
            "    out: List[str] = []\n"
            "    for raw in path_env.split(sep):\n"
            "        p = raw.strip()\n"
            "        if not p:\n"
            "            continue\n"
            "        while len(p) > 1 and p.endswith(('/', '\\\\')) and not (len(p) == 3 and p[1] == ':'):\n"
            "            p = p[:-1]\n"
            "        key = p.lower() if case_insensitive else p\n"
            "        if key not in seen:\n"
            "            seen.add(key)\n"
            "            out.append(p)\n"
            "    return sep.join(out)\n"
        ),
    ),
    _mk_fe(
        "cli_makefile_target_deps_topo",
        "cli_automation",
        "Build Tool DAG: Detect Stale Targets Requiring Rebuild From Dirty Files",
        "Given build rules `rules: dict[str, list[str]]` (`target -> dependencies`) and modified source files `dirty: set[str]`, propagate staleness upstream so any target transitively depending on a dirty node is marked stale, returning sorted stale rule targets in `rules`.",
        "find_stale_build_targets",
        [
            "r = {'app':['lib.o','main.o'], 'lib.o':['lib.c'], 'main.o':['main.c'], 'docs':['readme.md']}; assert find_stale_build_targets(r, {'lib.c'}) == ['app', 'lib.o']",
            "assert find_stale_build_targets({'a':['b'],'b':['c']}, set()) == []",
            "assert find_stale_build_targets({}, {'a.c'}) == []",
            "assert find_stale_build_targets({'a':['b'],'b':['a']}, {'a'}) == ['a', 'b']",
        ],
        (
            "1. Reverse dependency edges `target -> deps` into `dep -> targets` so BFS from `dirty` seeds discovers all upstream targets needing rebuild!\n"
            "2. Intersect propagated dirty nodes with `rules.keys()` so source files themselves are omitted from build targets unless also listed as targets.\n"
            "3. Handle dependency cycles and empty dirty sets cleanly.\n"
            "4. Complexity: O(V + E log V) time and O(V + E) space."
        ),
        (
            "from collections import defaultdict, deque\n"
            "from typing import Deque, Dict, List, Set\n\n\n"
            "def find_stale_build_targets(rules: Dict[str, List[str]], dirty: Set[str]) -> List[str]:\n"
            '    """Propagate dirty source files upstream through build dependency graph."""\n'
            "    if not rules or not dirty:\n"
            "        return []\n"
            "    rev: Dict[str, List[str]] = defaultdict(list)\n"
            "    for tgt, deps in rules.items():\n"
            "        for d in deps:\n"
            "            rev[d].append(tgt)\n"
            "    stale: Set[str] = set(dirty)\n"
            "    q: Deque[str] = deque(dirty)\n"
            "    while q:\n"
            "        cur = q.popleft()\n"
            "        for up in rev[cur]:\n"
            "            if up not in stale:\n"
            "                stale.add(up)\n"
            "                q.append(up)\n"
            "    return sorted(stale & set(rules.keys()))\n"
        ),
    ),
    _mk_fe(
        "cli_shell_env_export_diff",
        "cli_automation",
        "Subprocess Env Snapshot Diff: Generate Minimal Set/Unset Commands",
        "Compare `before: dict[str, str]` and `after: dict[str, str]` environment snapshots and return sorted PowerShell commands: `\"$env:K = 'v'\"` for added/updated keys and `'Remove-Item Env:K'` for deleted keys (quoting values with `'` -> `''`).",
        "diff_env_to_powershell",
        [
            "assert diff_env_to_powershell({'A':'1','B':'2'}, {'B':'3','C':\"x'y\"}) == [\"$env:B = '3'\", \"$env:C = 'x''y'\", 'Remove-Item Env:A']",
            "assert diff_env_to_powershell({'A':'1'}, {'A':'1'}) == []",
            "assert diff_env_to_powershell({}, {}) == []",
            "assert diff_env_to_powershell({'X':'1'}, {}) == ['Remove-Item Env:X']",
        ],
        (
            "1. Partition keys across `before | after`: keys absent from `after` emit `Remove-Item Env:<key>`; keys added or changed emit `$env:<key> = '...'`.\n"
            "2. Escape single quotes inside PowerShell literal values (`'` -> `''`).\n"
            "3. Sort emitted commands deterministically for reproducible CI diffs.\n"
            "4. Complexity: O((N + M) log(N + M)) time and O(N + M) space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def diff_env_to_powershell(before: Dict[str, str], after: Dict[str, str]) -> List[str]:\n"
            '    """Compute deterministic PowerShell $env commands transforming before into after."""\n'
            "    cmds: List[str] = []\n"
            "    for k in sorted(set(before) | set(after)):\n"
            "        if k not in after:\n"
            "            cmds.append(f'Remove-Item Env:{k}')\n"
            "        elif before.get(k) != after[k]:\n"
            "            escaped = after[k].replace(\"'\", \"''\")\n"
            "            cmds.append(f\"$env:{k} = '{escaped}'\")\n"
            "    return sorted(cmds)\n"
        ),
    ),
    _mk_fe(
        "fe_dom_event_bubbling_propagation",
        "frontend_engineering",
        "DOM Event Capture & Bubble Simulator (`stopPropagation` & `stopImmediatePropagation`)",
        "Given DOM tree `parents: dict[str, str | None]` (`node -> parent`), listener registrations `listeners: dict[tuple[str, str], list[tuple[str, str]]]` (`(node, 'capture'|'bubble') -> [(listener_id, action)]` where `action` is `'ok'`, `'stop'`, or `'stop_immediate'`), and `target_node: str`, simulate W3C capture (`root -> target`) then bubble (`target -> root`) firing order. Return `[fired_listener_ids]`.",
        "simulate_dom_event_dispatch",
        [
            "p = {'btn':'div','div':'body','body':None}; lst = {('body','capture'):[('c1','ok')], ('btn','bubble'):[('b1','stop')], ('div','bubble'):[('d1','ok')]}; assert simulate_dom_event_dispatch(p, lst, 'btn') == ['c1', 'b1']",
            "p = {'btn':'div','div':None}; lst = {('btn','bubble'):[('b1','stop_immediate'),('b2','ok')], ('div','bubble'):[('d1','ok')]}; assert simulate_dom_event_dispatch(p, lst, 'btn') == ['b1']",
            "assert simulate_dom_event_dispatch({'a':None}, {}, 'a') == []",
            "p = {'btn':'div','div':None}; lst = {('div','capture'):[('dc','stop')], ('btn','bubble'):[('bb','ok')]}; assert simulate_dom_event_dispatch(p, lst, 'btn') == ['dc']",
        ],
        (
            "1. Build ancestor chain `[target, ..., root]` with cycle safety and reverse it for Capture phase (`root -> ... -> target`), followed by Bubble phase (`target -> ... -> root`).\n"
            "2. Fire capture listeners along capture path (setting `stop_prop` on `'stop'` or `'stop_immediate'`, and halting sibling listeners on current node immediately on `'stop_immediate'`).\n"
            "3. Only proceed to subsequent nodes/bubble phase while `not stop_prop`.\n"
            "4. Complexity: O(depth + L) time and O(depth + L) space."
        ),
        (
            "from typing import Dict, List, Optional, Set, Tuple\n\n\n"
            "def simulate_dom_event_dispatch(\n"
            "    parents: Dict[str, Optional[str]],\n"
            "    listeners: Dict[Tuple[str, str], List[Tuple[str, str]]],\n"
            "    target: str,\n"
            ") -> List[str]:\n"
            '    """Simulate W3C DOM capture and bubble event phases with propagation stops."""\n'
            "    chain: List[str] = []\n"
            "    cur: Optional[str] = target\n"
            "    seen: Set[str] = set()\n"
            "    while cur is not None and cur not in seen:\n"
            "        chain.append(cur)\n"
            "        seen.add(cur)\n"
            "        cur = parents.get(cur)\n"
            "    fired: List[str] = []\n"
            "    stopped = False\n"
            "    phases = [('capture', list(reversed(chain))), ('bubble', chain)]\n"
            "    for phase, path in phases:\n"
            "        if stopped:\n"
            "            break\n"
            "        for node in path:\n"
            "            if stopped:\n"
            "                break\n"
            "            for lid, act in listeners.get((node, phase), []):\n"
            "                fired.append(lid)\n"
            "                if act in ('stop', 'stop_immediate'):\n"
            "                    stopped = True\n"
            "                    if act == 'stop_immediate':\n"
            "                        break\n"
            "    return fired\n"
        ),
    ),
    _mk_fe(
        "fe_css_grid_auto_placement",
        "frontend_engineering",
        "CSS Grid Dense Auto-Placement (`cols` Width + Spanning Cards)",
        "Given `num_cols >= 1` and item column spans `spans: list[int]` (`1 <= span <= num_cols`), place each item into the earliest `(row, col)` grid cell in row-major order where `span` consecutive cells fit without overflowing `num_cols` or colliding with occupied cells (CSS `grid-auto-flow: dense`). Return `[(row, col, span)]`.",
        "css_grid_dense_place",
        [
            "assert css_grid_dense_place(3, [2, 2, 1]) == [(0, 0, 2), (1, 0, 2), (0, 2, 1)]",
            "assert css_grid_dense_place(2, [2, 1, 1]) == [(0, 0, 2), (1, 0, 1), (1, 1, 1)]",
            "assert css_grid_dense_place(3, []) == []",
            "assert css_grid_dense_place(1, [1, 1]) == [(0, 0, 1), (1, 0, 1)]",
        ],
        (
            "1. Dense auto-placement resets the scan cursor to `(0, 0)` for every card, filling earlier `1`-col gaps left by wider items!\n"
            "2. Store dynamically growing rows of `num_cols` booleans; clamp `span = min(num_cols, max(1, s))` so oversized cards never spin infinitely.\n"
            "3. Mark `[c .. c + span)` occupied and record `(r, c, span)`.\n"
            "4. Complexity: O(N * rows * num_cols) time and O(rows * num_cols) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def css_grid_dense_place(num_cols: int, spans: List[int]) -> List[Tuple[int, int, int]]:\n"
            '    """Place grid items using CSS grid-auto-flow: dense packing."""\n'
            "    cols = max(1, int(num_cols))\n"
            "    grid: List[List[bool]] = []\n"
            "    out: List[Tuple[int, int, int]] = []\n"
            "    for raw_s in spans:\n"
            "        sp = min(cols, max(1, int(raw_s)))\n"
            "        r = 0\n"
            "        placed = False\n"
            "        while not placed:\n"
            "            if r == len(grid):\n"
            "                grid.append([False] * cols)\n"
            "            for c in range(cols - sp + 1):\n"
            "                if not any(grid[r][c:c + sp]):\n"
            "                    for k in range(c, c + sp):\n"
            "                        grid[r][k] = True\n"
            "                    out.append((r, c, sp))\n"
            "                    placed = True\n"
            "                    break\n"
            "            r += 1\n"
            "    return out\n"
        ),
    ),
    _mk_fe(
        "cli_jsonl_stream_filter_and_redact",
        "cli_automation",
        "CLI JSONL Pipeline: Parse Lines, Filter Predicate & Scrub Sensitive Keys",
        "Given raw JSONL lines `raw_lines: list[str]`, `required_level: str | None`, and `secret_keys: set[str]`, skip blank/corrupt JSON lines, filter to records matching `level == required_level` (when set), replace any matching `secret_keys` (top-level or nested dict) with `'[REDACTED]'`, and return valid dicts.",
        "filter_and_redact_jsonl",
        [
            "lines = ['{\"level\":\"err\",\"api_key\":\"sk1\",\"meta\":{\"token\":\"t\"}}', 'bad{', '{\"level\":\"info\",\"api_key\":\"x\"}']; assert filter_and_redact_jsonl(lines, 'err', {'api_key','token'}) == [{'level':'err','api_key':'[REDACTED]','meta':{'token':'[REDACTED]'}}]",
            "assert filter_and_redact_jsonl(['', '{\"a\":1}'], None, set()) == [{'a': 1}]",
            "assert filter_and_redact_jsonl([], 'err', {'token'}) == []",
            "assert filter_and_redact_jsonl(['[1,2,3]'], None, set()) == []",
        ],
        (
            "1. Parse each non-empty line inside `try/except json.JSONDecodeError`, retaining only JSON objects (`isinstance(obj, dict)`).\n"
            "2. Filter on `required_level` BEFORE recursive key scrubbing so unmatched lines avoid allocation overhead.\n"
            "3. Recursively traverse nested dicts/lists replacing values for any key matching `secret_keys` (case-insensitive optional, here exact set) with `'[REDACTED]'`.\n"
            "4. Complexity: O(total_bytes) time and space."
        ),
        (
            "import json\n"
            "from typing import Any, Dict, List, Optional, Set\n\n\n"
            "def filter_and_redact_jsonl(\n"
            "    raw_lines: List[str],\n"
            "    required_level: Optional[str],\n"
            "    secret_keys: Set[str],\n"
            ") -> List[Dict[str, Any]]:\n"
            '    """Parse JSONL log lines safely, filter by level, and redact secret keys recursively."""\n'
            "    def scrub(v: Any) -> Any:\n"
            "        if isinstance(v, dict):\n"
            "            return {k: ('[REDACTED]' if k in secret_keys else scrub(val)) for k, val in v.items()}\n"
            "        if isinstance(v, list):\n"
            "            return [scrub(x) for x in v]\n"
            "        return v\n\n"
            "    out: List[Dict[str, Any]] = []\n"
            "    for raw in raw_lines:\n"
            "        s = raw.strip()\n"
            "        if not s:\n"
            "            continue\n"
            "        try:\n"
            "            obj = json.loads(s)\n"
            "        except json.JSONDecodeError:\n"
            "            continue\n"
            "        if not isinstance(obj, dict):\n"
            "            continue\n"
            "        if required_level is not None and obj.get('level') != required_level:\n"
            "            continue\n"
            "        out.append(scrub(obj))\n"
            "    return out\n"
        ),
    ),
    _mk_fe(
        "cli_byte_size_human_parser",
        "cli_automation",
        "CLI Size Parser: Parse IEC (`KiB/MiB/GiB`) & SI (`KB/MB/GB`) Byte Suffixes",
        "Implement `parse_human_bytes(spec: str) -> int` converting strings like `'512'`, `'4KB'` (`4000`), `'2KiB'` (`2048`), `'1.5 MiB'` (`1572864`) case-insensitively into integer byte counts, raising `ValueError` on negative or malformed inputs.",
        "parse_human_bytes",
        [
            "assert parse_human_bytes('2KiB') == 2048 and parse_human_bytes('2KB') == 2000",
            "assert parse_human_bytes('1.5 MiB') == 1572864",
            "assert parse_human_bytes('512B') == 512 and parse_human_bytes('256') == 256",
            "ok = False\ntry:\n    parse_human_bytes('-5KB')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Distinguish SI decimal units (`kb/mb/gb/tb` = `1000^k`) from IEC binary units (`kib/mib/gib/tib` = `1024^k`) using case-insensitive regex matching.\n"
            "2. Reject negative signs or empty strings immediately with `ValueError`.\n"
            "3. Multiply parsed float mantissa by the unit multiplier and convert to integer bytes.\n"
            "4. Complexity: O(L) regex match time and O(1) space."
        ),
        (
            "import re\n\n\n"
            "def parse_human_bytes(spec: str) -> int:\n"
            '    """Parse SI (KB/MB/GB) and IEC (KiB/MiB/GiB) byte sizes to integer bytes."""\n'
            "    m = re.fullmatch(r'\\s*(\\d+(?:\\.\\d+)?)\\s*([A-Za-z]*)\\s*', spec)\n"
            "    if not m:\n"
            "        raise ValueError(f'Invalid byte size: {spec!r}')\n"
            "    num = float(m.group(1))\n"
            "    unit = m.group(2).lower()\n"
            "    mults = {\n"
            "        '': 1, 'b': 1,\n"
            "        'k': 1000, 'kb': 1000, 'm': 1000**2, 'mb': 1000**2, 'g': 1000**3, 'gb': 1000**3, 'tb': 1000**4,\n"
            "        'ki': 1024, 'kib': 1024, 'mi': 1024**2, 'mib': 1024**2, 'gi': 1024**3, 'gib': 1024**3, 'tib': 1024**4,\n"
            "    }\n"
            "    if unit not in mults:\n"
            "        raise ValueError(f'Unknown unit: {unit!r}')\n"
            "    return int(num * mults[unit])\n"
        ),
    ),
    _mk_fe(
        "cli_duration_interval_parser",
        "cli_automation",
        "CLI Duration Parser (`1h30m15s500ms` -> Total Milliseconds)",
        "Parse compound human duration strings consisting of `<float><unit>` segments (`ms`, `s`, `m`, `h`, `d`) into exact total integer milliseconds, raising `ValueError` if empty or invalid tokens remain.",
        "parse_duration_ms",
        [
            "assert parse_duration_ms('1h30m') == 5400000",
            "assert parse_duration_ms('2s500ms') == 2500",
            "assert parse_duration_ms('1.5s') == 1500",
            "ok = False\ntry:\n    parse_duration_ms('bad')\nexcept ValueError:\n    ok = True\nassert ok",
        ],
        (
            "1. Validate that the ENTIRE stripped string consists strictly of one or more `(\\d+(?:\\.\\d+)?)(ms|s|m|h|d)` tokens so trailing garbage (`'5sfoo'`) raises `ValueError` instead of partially parsing!\n"
            "2. Match `'ms'` BEFORE `'m'` in the regex alternation so `'500ms'` never splits as `500m + s`!\n"
            "3. Accumulate exact millisecond equivalents and round safely.\n"
            "4. Complexity: O(L) regex scan time and O(1) space."
        ),
        (
            "import re\n\n\n"
            "def parse_duration_ms(spec: str) -> int:\n"
            '    """Parse compound duration strings like 1h30m500ms into total milliseconds."""\n'
            "    s = spec.strip()\n"
            "    if not s or not re.fullmatch(r'(?:\\d+(?:\\.\\d+)?(?:ms|s|m|h|d)\\s*)+', s):\n"
            "        raise ValueError(f'Invalid duration: {spec!r}')\n"
            "    scale = {'ms': 1, 's': 1000, 'm': 60_000, 'h': 3_600_000, 'd': 86_400_000}\n"
            "    tot = 0.0\n"
            "    for num, unit in re.findall(r'(\\d+(?:\\.\\d+)?)(ms|s|m|h|d)', s):\n"
            "        tot += float(num) * scale[unit]\n"
            "    return round(tot)\n"
        ),
    ),
    _mk_fe(
        "cli_template_mustache_safe_render",
        "cli_automation",
        "Safe Mustache-Style CLI Template Engine (`{{a.b}}` Nested Lookup Without `eval`)",
        "Implement `render_mustache_safe(template: str, ctx: dict[str, Any]) -> str` resolving dotted lookup paths `{{ user.name }}` recursively across nested dicts without ever calling `eval` (defaulting missing keys to `''` and stringifying leaves).",
        "render_mustache_safe",
        [
            "assert render_mustache_safe('Hi {{ user.name }} ({{port}})', {'user':{'name':'Ada'},'port':8080}) == 'Hi Ada (8080)'",
            "assert render_mustache_safe('{{missing.path}}ok', {}) == 'ok'",
            "assert render_mustache_safe('{{a}}', {'a':'{{b}}','b':'X'}) == '{{b}}'",
            "assert render_mustache_safe('', {'a':1}) == ''",
        ],
        (
            "1. Single-pass `re.sub(r'\\{\\{\\s*([A-Za-z0-9_.]+)\\s*\\}\\}', ...)` prevents recursive template injection where `{{a}}` expanding to `{{b}}` would re-evaluate user data!\n"
            "2. Walk dotted keys safely using `.get()` ONLY on `isinstance(cur, dict)` (never `getattr` / `eval`!).\n"
            "3. Handle missing intermediate paths and empty templates cleanly.\n"
            "4. Complexity: O(|template| + depth) time and O(|output|) space."
        ),
        (
            "import re\n"
            "from typing import Any, Dict\n\n\n"
            "def render_mustache_safe(template: str, ctx: Dict[str, Any]) -> str:\n"
            '    """Render {{a.b}} placeholders in one pass via safe dict-key traversal."""\n'
            "    def lookup(m: re.Match[str]) -> str:\n"
            "        cur: Any = ctx\n"
            "        for part in m.group(1).split('.'):\n"
            "            if isinstance(cur, dict) and part in cur:\n"
            "                cur = cur[part]\n"
            "            else:\n"
            "                return ''\n"
            "        return '' if cur is None else str(cur)\n\n"
            "    return re.sub(r'\\{\\{\\s*([A-Za-z0-9_.]+)\\s*\\}\\}', lookup, template)\n"
        ),
    ),
    _mk_fe(
        "fe_viewport_intersection_ratio",
        "frontend_engineering",
        "IntersectionObserver Visibility Ratio Calculator (Axis-Aligned Boxes)",
        "Given element bounding rect `(ex, ey, ew, eh)` and viewport rect `(vx, vy, vw, vh)`, compute `intersectionRatio = intersection_area / element_area` rounded to 4 decimal places (`0.0` if non-overlapping or zero-area element).",
        "intersection_observer_ratio",
        [
            "assert intersection_observer_ratio((0, 0, 100, 100), (50, 50, 200, 200)) == 0.25",
            "assert intersection_observer_ratio((10, 10, 20, 20), (0, 0, 100, 100)) == 1.0",
            "assert intersection_observer_ratio((200, 200, 50, 50), (0, 0, 100, 100)) == 0.0",
            "assert intersection_observer_ratio((0, 0, 0, 50), (0, 0, 100, 100)) == 0.0",
        ],
        (
            "1. Compute 1D overlap widths along X (`max(0, min(ex + ew, vx + vw) - max(ex, vx))`) and Y symmetrically.\n"
            "2. Guard zero or negative `ew`/`eh` before dividing `overlap_area / elem_area`.\n"
            "3. Handle disjoint, contained, and partial-overlap cases cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n"
            "Rect = Tuple[float, float, float, float]\n\n\n"
            "def intersection_observer_ratio(elem: Rect, viewport: Rect) -> float:\n"
            '    """Compute IntersectionObserver visibility ratio of element within viewport."""\n'
            "    ex, ey, ew, eh = elem\n"
            "    vx, vy, vw, vh = viewport\n"
            "    if ew <= 0.0 or eh <= 0.0 or vw <= 0.0 or vh <= 0.0:\n"
            "        return 0.0\n"
            "    ix = max(0.0, min(ex + ew, vx + vw) - max(ex, vx))\n"
            "    iy = max(0.0, min(ey + eh, vy + vh) - max(ey, vy))\n"
            "    return round((ix * iy) / (ew * eh), 4)\n"
        ),
    ),
    _mk_fe(
        "fe_router_query_param_pagination_links",
        "frontend_engineering",
        "Pagination Widget Model: Compact Page Window with Ellipsis (`1 ... 4 [5] 6 ... 20`)",
        "Given `current_page` (`1..total_pages`), `total_pages >= 0`, and `siblings >= 1`, generate pagination entries mixing integer page numbers and `'...'` ellipsis gaps so first page `1`, last page `total_pages`, and `[current - siblings .. current + siblings]` always appear without awkward 1-page ellipses (a gap of exact size 1 displays the page number instead of `'...'`!).",
        "build_pagination_items",
        [
            "assert build_pagination_items(5, 20, 1) == [1, '...', 4, 5, 6, '...', 20]",
            "assert build_pagination_items(3, 7, 1) == [1, 2, 3, 4, '...', 7]",
            "assert build_pagination_items(1, 5, 1) == [1, 2, '...', 5]",
            "assert build_pagination_items(1, 0, 1) == []",
        ],
        (
            "1. Always include page `1`, page `total_pages`, and clamped window `[max(1, cur - siblings) .. min(total, cur + siblings)]` in a sorted unique list.\n"
            "2. Iterate consecutive pairs `(a, b)`: if `b - a == 2`, emit page `a + 1` (never hide a single page behind `'...'`!); if `b - a > 2`, emit `'...'`.\n"
            "3. Handle `total_pages <= 0` returning `[]` and small page counts cleanly.\n"
            "4. Complexity: O(siblings) time and space."
        ),
        (
            "from typing import List, Union\n\n\n"
            "def build_pagination_items(\n"
            "    current_page: int,\n"
            "    total_pages: int,\n"
            "    siblings: int = 1,\n"
            ") -> List[Union[int, str]]:\n"
            '    """Build compact pagination numbers with smart ellipsis suppression on 1-gaps."""\n'
            "    if total_pages <= 0:\n"
            "        return []\n"
            "    cur = min(total_pages, max(1, current_page))\n"
            "    pages = {1, total_pages}\n"
            "    for p in range(max(1, cur - siblings), min(total_pages, cur + siblings) + 1):\n"
            "        pages.add(p)\n"
            "    ordered = sorted(pages)\n"
            "    out: List[Union[int, str]] = [ordered[0]]\n"
            "    for p in ordered[1:]:\n"
            "        prev = int(out[-1])\n"
            "        if p - prev == 2:\n"
            "            out.append(prev + 1)\n"
            "        elif p - prev > 2:\n"
            "            out.append('...')\n"
            "        out.append(p)\n"
            "    return out\n"
        ),
    ),
    _mk_fe(
        "fe_url_base_relative_resolver",
        "frontend_engineering",
        "Browser URL Relative Path Resolver (`resolve_relative_url(base, ref)`)",
        "Without `urllib`, resolve a relative `ref` (`'/abs'`, `'./sub'`, `'../up'`, or `'https://...'`) against `base` (`'https://example.com/a/b/index.html'`) normalizing `.` and `..` segments cleanly.",
        "resolve_relative_url",
        [
            "assert resolve_relative_url('https://ex.com/a/b/index.html', '../c/app.js') == 'https://ex.com/a/c/app.js'",
            "assert resolve_relative_url('https://ex.com/a/b/', '/root.css') == 'https://ex.com/root.css'",
            "assert resolve_relative_url('https://ex.com/a', 'https://cdn.ex/x.js') == 'https://cdn.ex/x.js'",
            "assert resolve_relative_url('https://ex.com/a/b', './same.html') == 'https://ex.com/a/same.html'",
        ],
        (
            "1. If `ref` starts with `'http://'` or `'https://'`, return `ref` unchanged.\n"
            "2. Extract `origin` (`scheme://host`) and `base_path` from `base`; root-relative `ref` (`'/'...`) uses `[]` directory base, whereas path-relative `ref` drops the filename after the last `'/'` of `base_path`.\n"
            "3. Resolve `'.'` and `'..'` segments via a stack clamped at root `origin + '/'`.\n"
            "4. Complexity: O(|base| + |ref|) time and space."
        ),
        (
            "from typing import List\n\n\n"
            "def resolve_relative_url(base: str, ref: str) -> str:\n"
            '    """Resolve relative or root-relative URL against base URL without urllib."""\n'
            "    if ref.startswith(('https://', 'http://')):\n"
            "        return ref\n"
            "    scheme_end = base.find('://')\n"
            "    slash_after_host = base.find('/', scheme_end + 3)\n"
            "    if slash_after_host == -1:\n"
            "        origin, bpath = base, '/'\n"
            "    else:\n"
            "        origin, bpath = base[:slash_after_host], base[slash_after_host:]\n"
            "    if ref.startswith('/'):\n"
            "        combined = ref\n"
            "    else:\n"
            "        base_dir = bpath[:bpath.rfind('/') + 1]\n"
            "        combined = base_dir + ref\n"
            "    stack: List[str] = []\n"
            "    for seg in combined.split('/'):\n"
            "        if not seg or seg == '.':\n"
            "            continue\n"
            "        if seg == '..':\n"
            "            if stack:\n"
            "                stack.pop()\n"
            "        else:\n"
            "            stack.append(seg)\n"
            "    return origin + '/' + '/'.join(stack)\n"
        ),
    ),
    _mk_fe(
        "cli_jsonl_ndjson_dedup_stream",
        "cli_automation",
        "CLI Log Compactor: Streaming Deduplication by Content Key Preserving First Order",
        "Given JSON-serialized or raw log items `(key, payload)` and optional `window_limit: int` (`0` = unbounded), stream items skipping duplicates seen within the last `window_limit` unique items (LRU/FIFO sliding dedup cache) and return surviving `[(key, payload)]`.",
        "stream_dedup_with_window",
        [
            "assert stream_dedup_with_window([('a','1'),('b','2'),('a','9'),('c','3'),('a','4')], 2) == [('a','1'),('b','2'),('c','3'),('a','4')]",
            "assert stream_dedup_with_window([('a','1'),('a','2')], 0) == [('a','1')]",
            "assert stream_dedup_with_window([], 5) == []",
            "assert stream_dedup_with_window([('x','1'),('y','2')], 1) == [('x','1'),('y','2')]",
        ],
        (
            "1. Unbounded deduplication (`window_limit <= 0`) uses an exact `seen` set in O(1) per record.\n"
            "2. Bounded window deduplication (`window_limit > 0`) uses an `OrderedDict` (FIFO eviction when `len > window_limit`) so stale keys drop off once `window_limit` newer unique keys pass!\n"
            "3. Preserve original insertion order across surviving entries cleanly.\n"
            "4. Complexity: O(N) time and O(min(N, window_limit)) space."
        ),
        (
            "from collections import OrderedDict\n"
            "from typing import List, Tuple\n\n\n"
            "def stream_dedup_with_window(\n"
            "    items: List[Tuple[str, str]],\n"
            "    window_limit: int = 0,\n"
            ") -> List[Tuple[str, str]]:\n"
            '    """Deduplicate stream items by key either globally or over last window_limit uniques."""\n'
            "    if not items:\n"
            "        return []\n"
            "    seen: OrderedDict[str, None] = OrderedDict()\n"
            "    out: List[Tuple[str, str]] = []\n"
            "    for k, v in items:\n"
            "        if k in seen:\n"
            "            continue\n"
            "        if window_limit > 0 and len(seen) >= window_limit:\n"
            "            seen.popitem(last=False)\n"
            "        seen[k] = None\n"
            "        out.append((k, v))\n"
            "    return out\n"
        ),
    ),
    _mk_fe(
        "cli_ps_exit_code_gate_rewrite",
        "cli_automation",
        "PowerShell 5.1 Command Rewriter: Convert `cmd1 && cmd2` Into Checked Statements",
        "Given a non-quoted list of command steps `steps: list[str]`, emit a single-line PowerShell 5.1 safe command sequence chaining every step with `; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }; ` between steps.",
        "build_ps51_checked_pipeline",
        [
            "assert build_ps51_checked_pipeline(['pytest', 'git push']) == 'pytest; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }; git push'",
            "assert build_ps51_checked_pipeline(['only']) == 'only'",
            "assert build_ps51_checked_pipeline([' ', '']) == ''",
            "assert build_ps51_checked_pipeline(['a', 'b', 'c']).count('$LASTEXITCODE') == 4",
        ],
        (
            "1. Filter blank whitespace steps so empty segments never produce syntax errors around semicolons.\n"
            "2. Join consecutive non-empty steps with `; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }; ` so Windows PowerShell 5.1 halts immediately when any native executable exits non-zero.\n"
            "3. Single-step pipelines avoid redundant exit-code scaffolding.\n"
            "4. Complexity: O(N) time and O(N) string space."
        ),
        (
            "from typing import List\n\n\n"
            "def build_ps51_checked_pipeline(steps: List[str]) -> str:\n"
            '    """Join CLI steps with PowerShell 5.1 $LASTEXITCODE fail-fast checks."""\n'
            "    clean = [s.strip() for s in steps if s.strip()]\n"
            "    if not clean:\n"
            "        return ''\n"
            "    sep = '; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }; '\n"
            "    return sep.join(clean)\n"
        ),
    ),
    _mk_fe(
        "fe_accessibility_focus_trap_cycle",
        "frontend_engineering",
        "Modal Focus-Trap Simulator (`Tab` & `Shift+Tab` Circular Wrap)",
        "Given ordered focusable element IDs inside a modal `focusables: list[str]`, current focused element `active_id`, and `shift_held: bool`, return the next focused element ID wrapping `Tab` forward from last -> first and `Shift+Tab` backward from first -> last (`None` if `focusables` empty).",
        "next_modal_focus_target",
        [
            "assert next_modal_focus_target(['close', 'input', 'submit'], 'submit', False) == 'close'",
            "assert next_modal_focus_target(['close', 'input', 'submit'], 'close', True) == 'submit'",
            "assert next_modal_focus_target(['a', 'b'], 'outside', False) == 'a'",
            "assert next_modal_focus_target([], 'a', False) is None",
        ],
        (
            "1. Modal dialog accessibility (WCAG 2.1.2) prevents `Tab` from escaping into background page landmarks.\n"
            "2. If `active_id` is absent or outside the modal, recover cleanly to `'first'` on forward `Tab` or `'last'` on `Shift+Tab`.\n"
            "3. Modular arithmetic `(idx + delta) % n` handles wrap-around cleanly in O(N) lookup time.\n"
            "4. Complexity: O(N) time and O(1) extra space."
        ),
        (
            "from typing import List, Optional\n\n\n"
            "def next_modal_focus_target(\n"
            "    focusables: List[str],\n"
            "    active_id: str,\n"
            "    shift_held: bool,\n"
            ") -> Optional[str]:\n"
            '    """Compute next wrapped element ID inside an accessible modal focus trap."""\n'
            "    if not focusables:\n"
            "        return None\n"
            "    n = len(focusables)\n"
            "    if active_id not in focusables:\n"
            "        return focusables[-1] if shift_held else focusables[0]\n"
            "    idx = focusables.index(active_id)\n"
            "    nxt = (idx - 1) % n if shift_held else (idx + 1) % n\n"
            "    return focusables[nxt]\n"
        ),
    ),
    _mk_fe(
        "fe_css_clamp_fluid_typography",
        "frontend_engineering",
        "CSS Fluid `clamp(min_px, vw_coeff * vw + rem_px, max_px)` Evaluator",
        "Compute the exact pixel font size produced by CSS `clamp(min_px, slope_vw * viewport_w / 100 + base_px, max_px)` rounded to 2 decimals across arbitrary viewport widths.",
        "eval_css_clamp_px",
        [
            "assert eval_css_clamp_px(16.0, 2.0, 8.0, 32.0, 300.0) == 16.0",
            "assert eval_css_clamp_px(16.0, 2.0, 8.0, 32.0, 800.0) == 24.0",
            "assert eval_css_clamp_px(16.0, 2.0, 8.0, 32.0, 1440.0) == 32.0",
            "assert eval_css_clamp_px(20.0, 1.0, 0.0, 16.0, 1000.0) == 20.0",
        ],
        (
            "1. CSS spec `clamp(MIN, VAL, MAX)` resolves strictly as `max(MIN, min(VAL, MAX))` so `MIN` ALWAYS wins if `MIN > MAX`!\n"
            "2. Evaluate `preferred = slope_vw * (viewport_w / 100.0) + base_px` and apply `max(min_px, min(preferred, max_px))`.\n"
            "3. Handle inverted `min > max` and extreme viewports cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "def eval_css_clamp_px(\n"
            "    min_px: float,\n"
            "    slope_vw: float,\n"
            "    base_px: float,\n"
            "    max_px: float,\n"
            "    viewport_w: float,\n"
            ") -> float:\n"
            '    """Evaluate CSS clamp(min, preferred_vw_plus_base, max) per CSS Values spec."""\n'
            "    pref = slope_vw * (viewport_w / 100.0) + base_px\n"
            "    return round(max(min_px, min(pref, max_px)), 2)\n"
        ),
    ),
    _mk_fe(
        "cli_regex_multiline_secret_redactor",
        "cli_automation",
        "CLI Stdout Secret Redactor (Bearer, GitHub `ghp_`, `sk-*`, AWS `AKIA*`)",
        "Implement `scrub_cli_secrets(text: str) -> tuple[str, int]` redacting `Bearer <tok>`, `ghp_<chars>`, `sk-[A-Za-z0-9_-]{8,}`, and `AKIA[0-9A-Z]{16}` tokens with `'[SECRET]'` and returning `(scrubbed_text, redaction_count)`.",
        "scrub_cli_secrets",
        [
            "txt, cnt = scrub_cli_secrets('Authorization: Bearer tok123 and AKIAIOSFODNN7EXAMPLE'); assert cnt == 2 and 'tok123' not in txt and 'AKIA' not in txt",
            "txt, cnt = scrub_cli_secrets('key=sk-proj1234567890 token=ghp_abcDEF12345678'); assert cnt == 2 and txt == 'key=[SECRET] token=[SECRET]'",
            "assert scrub_cli_secrets('clean stdout line') == ('clean stdout line', 0)",
            "assert scrub_cli_secrets('') == ('', 0)",
        ],
        (
            "1. Apply `Bearer ` pattern BEFORE generic token patterns so `'Authorization: Bearer tok123'` becomes `'Authorization: Bearer [SECRET]'` cleanly.\n"
            "2. Use `re.subn` in ordered passes summing replacement counts across `Bearer`, `AKIA[0-9A-Z]{16}`, `ghp_[A-Za-z0-9_]{8,}`, and `sk-[A-Za-z0-9_-]{8,}`.\n"
            "3. Preserve surrounding log lines and handle empty strings cleanly.\n"
            "4. Complexity: O(L) regex passes and O(L) space."
        ),
        (
            "import re\n"
            "from typing import Tuple\n\n\n"
            "def scrub_cli_secrets(text: str) -> Tuple[str, int]:\n"
            '    """Redact Bearer, AWS AKIA, GitHub ghp_, and OpenAI sk- tokens from CLI text."""\n'
            "    if not text:\n"
            "        return ('', 0)\n"
            "    total = 0\n"
            "    s, n1 = re.subn(r'(?i)(Bearer\\s+)[A-Za-z0-9._~+/-]+=*', r'\\1[SECRET]', text)\n"
            "    total += n1\n"
            "    for pat in (r'\\bAKIA[0-9A-Z]{16}\\b', r'\\bghp_[A-Za-z0-9_]{8,}\\b', r'\\bsk-[A-Za-z0-9_-]{8,}\\b'):\n"
            "        s, n = re.subn(pat, '[SECRET]', s)\n"
            "        total += n\n"
            "    return (s, total)\n"
        ),
    ),
    _mk_fe(
        "cli_makefile_parallel_job_walltime",
        "cli_automation",
        "Parallel Build DAG Critical Path & Minimum Makespan (`-j infinity`)",
        "Given task durations `durations: dict[str, int]` and dependency edges `deps: dict[str, list[str]]` (`task -> prereq_list`), compute the minimum parallel makespan (longest weighted path in DAG) returning `(makespan, critical_tail_task)`.",
        "dag_parallel_makespan",
        [
            "d = {'a':2,'b':5,'c':3,'link':4}; deps = {'a':[],'b':[],'c':['a'],'link':['b','c']}; assert dag_parallel_makespan(d, deps) == (9, 'link')",
            "assert dag_parallel_makespan({}, {}) == (0, '')",
            "assert dag_parallel_makespan({'solo': 7}, {'solo': []}) == (7, 'solo')",
            "assert dag_parallel_makespan({'x':3,'y':10}, {'x':[],'y':[]}) == (10, 'y')",
        ],
        (
            "1. Memoized DAG longest-path DP: `finish[u] = duration[u] + max([0] + [finish[p] for p in deps[u]])`.\n"
            "2. The global maximum `finish[u]` over all tasks equals exact parallel `-j` makespan; break equal makespan ties alphabetically on task name.\n"
            "3. Handle empty task maps and independent disconnected tasks cleanly.\n"
            "4. Complexity: O(V + E) time and O(V) memo space."
        ),
        (
            "from typing import Dict, List, Tuple\n\n\n"
            "def dag_parallel_makespan(durations: Dict[str, int], deps: Dict[str, List[str]]) -> Tuple[int, str]:\n"
            '    """Compute minimum parallel DAG makespan and bottleneck completion task."""\n'
            "    if not durations:\n"
            "        return (0, '')\n"
            "    memo: Dict[str, int] = {}\n\n"
            "    def finish(u: str) -> int:\n"
            "        if u in memo:\n"
            "            return memo[u]\n"
            "        pre = max((finish(p) for p in deps.get(u, [])), default=0)\n"
            "        memo[u] = pre + durations[u]\n"
            "        return memo[u]\n\n"
            "    best_t, best_name = -1, ''\n"
            "    for t in sorted(durations):\n"
            "        ft = finish(t)\n"
            "        if ft > best_t:\n"
            "            best_t, best_name = ft, t\n"
            "    return (best_t, best_name)\n"
        ),
    ),
    _mk_fe(
        "fe_tree_breadcrumb_path_builder",
        "frontend_engineering",
        "File Explorer Breadcrumb & Expand-Ancestor State Builder",
        "Given tree nodes `parents: dict[str, str | None]` and `selected_id: str`, return `(breadcrumb_root_to_selected, expanded_ancestor_set)` (excluding `selected_id` itself from `expanded_ancestor_set`, cycle-guarded).",
        "build_explorer_breadcrumbs",
        [
            "p = {'app.py':'src', 'src':'repo', 'repo':None}; assert build_explorer_breadcrumbs(p, 'app.py') == (['repo','src','app.py'], {'repo','src'})",
            "assert build_explorer_breadcrumbs({'root': None}, 'root') == (['root'], set())",
            "assert build_explorer_breadcrumbs({}, 'missing') == ([], set())",
            "assert build_explorer_breadcrumbs({'a':'b','b':'a'}, 'a') == (['b','a'], {'b'})",
        ],
        (
            "1. Walk upward from `selected_id` via `parents` tracking a `visited` set so malformed cyclic parent maps never loop infinitely.\n"
            "2. Reverse the collected path to obtain root-to-leaf breadcrumbs; all elements strictly before `selected_id` form the exact set of folders needing `expanded=True` in the sidebar tree!\n"
            "3. Handle unknown `selected_id` cleanly (`([], set())`).\n"
            "4. Complexity: O(depth) time and O(depth) space."
        ),
        (
            "from typing import Dict, List, Optional, Set, Tuple\n\n\n"
            "def build_explorer_breadcrumbs(\n"
            "    parents: Dict[str, Optional[str]],\n"
            "    selected_id: str,\n"
            ") -> Tuple[List[str], Set[str]]:\n"
            '    """Build root-to-node breadcrumbs and expanded ancestor IDs safely."""\n'
            "    if selected_id not in parents:\n"
            "        return ([], set())\n"
            "    rev: List[str] = []\n"
            "    cur: Optional[str] = selected_id\n"
            "    seen: Set[str] = set()\n"
            "    while cur is not None and cur not in seen:\n"
            "        seen.add(cur)\n"
            "        rev.append(cur)\n"
            "        cur = parents.get(cur)\n"
            "    crumbs = list(reversed(rev))\n"
            "    return (crumbs, set(crumbs[:-1]))\n"
        ),
    ),
    _mk_fe(
        "cli_http_header_parser_fold",
        "cli_automation",
        "HTTP/1.1 Raw Header Block Parser (Case-Insensitive Keys & Multi-Value Comma Join)",
        "Parse raw HTTP header lines `raw_lines: list[str]` into `{lowercase_name: value}` trimming LWS whitespace and joining duplicate header names (`Set-Cookie` / `Via` / `Accept`) with `', '`, skipping malformed lines lacking `':'`.",
        "parse_http_headers",
        [
            "assert parse_http_headers(['Content-Type: application/json ', 'X-Tag: a', 'x-tag: b']) == {'content-type':'application/json', 'x-tag':'a, b'}",
            "assert parse_http_headers(['BadHeaderLine', ':emptykey']) == {}",
            "assert parse_http_headers([]) == {}",
            "assert parse_http_headers(['Host: api.dev:8443']) == {'host': 'api.dev:8443'}",
        ],
        (
            "1. RFC 7230 splits each header on the FIRST `':'` (`partition(':')`) so port numbers in `Host: api.dev:8443` remain intact!\n"
            "2. Normalize header names to lowercase, reject blank keys, strip OWS whitespace from values, and join repeated header keys with `', '`.\n"
            "3. Handle empty header lists and malformed lines gracefully.\n"
            "4. Complexity: O(N * L) time and O(N * L) dict space."
        ),
        (
            "from typing import Dict, List\n\n\n"
            "def parse_http_headers(raw_lines: List[str]) -> Dict[str, str]:\n"
            '    """Parse HTTP header lines into lowercase-keyed dict joining duplicate headers."""\n'
            "    out: Dict[str, str] = {}\n"
            "    for line in raw_lines:\n"
            "        if ':' not in line:\n"
            "            continue\n"
            "        k, _, v = line.partition(':')\n"
            "        name = k.strip().lower()\n"
            "        if not name:\n"
            "            continue\n"
            "        val = v.strip()\n"
            "        out[name] = f'{out[name]}, {val}' if name in out else val\n"
            "    return out\n"
        ),
    ),
    _mk_fe(
        "fe_svg_pie_donut_arc_angles",
        "frontend_engineering",
        "Zero-CDN SVG Donut Chart Slice Angles & Cumulative Offsets",
        "Given non-negative segment values `values: list[float]`, compute each non-zero segment's `(index, start_deg, sweep_deg, pct)` over `360.0` degrees starting at `-90.0` (12 o'clock), rounded to 2 decimal places (`[]` if sum `<= 0`).",
        "compute_donut_chart_slices",
        [
            "assert compute_donut_chart_slices([50.0, 25.0, 25.0]) == [(0, -90.0, 180.0, 50.0), (1, 90.0, 90.0, 25.0), (2, 180.0, 90.0, 25.0)]",
            "assert compute_donut_chart_slices([10.0, 0.0, 10.0]) == [(0, -90.0, 180.0, 50.0), (2, 90.0, 180.0, 50.0)]",
            "assert compute_donut_chart_slices([0.0, 0.0]) == []",
            "assert compute_donut_chart_slices([]) == []",
        ],
        (
            "1. Guard `total <= 0.0` and skip zero-value slices so zero-length SVG arcs never emit degenerate path geometry.\n"
            "2. Accumulate running `angle` starting from `-90.0` (top 12-o'clock origin), adding `sweep = 360.0 * (v / total)` per positive slice.\n"
            "3. Preserve original 0-based series indices for legend color alignment.\n"
            "4. Complexity: O(N) time and O(N) slice list space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def compute_donut_chart_slices(values: List[float]) -> List[Tuple[int, float, float, float]]:\n"
            '    """Compute SVG donut (idx, start_deg, sweep_deg, pct) starting at -90 deg."""\n'
            "    tot = sum(v for v in values if v > 0.0)\n"
            "    if tot <= 0.0:\n"
            "        return []\n"
            "    cur = -90.0\n"
            "    out: List[Tuple[int, float, float, float]] = []\n"
            "    for idx, v in enumerate(values):\n"
            "        if v <= 0.0:\n"
            "            continue\n"
            "        frac = v / tot\n"
            "        sweep = 360.0 * frac\n"
            "        out.append((idx, round(cur, 2), round(sweep, 2), round(frac * 100.0, 2)))\n"
            "        cur += sweep\n"
            "    return out\n"
        ),
    ),
    _mk_fe(
        "cli_diff_stat_summary_parser",
        "cli_automation",
        "Unified Diff `--numstat` Aggregator: Total Added/Removed Lines & Binary Files",
        "Given git `--numstat` lines `['12\\t3\\tsrc/a.py', '-\\t-\\timg.png', ...]` (`added\\tdeleted\\tpath`), compute `{'files': int, 'insertions': int, 'deletions': int, 'binary_files': sorted_list}`.",
        "summarize_git_numstat",
        [
            "assert summarize_git_numstat(['10\\t2\\ta.py', '-\\t-\\tlogo.png', '5\\t0\\tb.py']) == {'files':3,'insertions':15,'deletions':2,'binary_files':['logo.png']}",
            "assert summarize_git_numstat([]) == {'files':0,'insertions':0,'deletions':0,'binary_files':[]}",
            "assert summarize_git_numstat(['0\\t0\\tempty.txt']) == {'files':1,'insertions':0,'deletions':0,'binary_files':[]}",
            "assert summarize_git_numstat(['badline']) == {'files':0,'insertions':0,'deletions':0,'binary_files':[]}",
        ],
        (
            "1. Git marks binary diffs with `'-'` placeholders instead of integer counts in `--numstat`.\n"
            "2. Split each valid line into 3 tab-delimited columns: count `'binary_files'` when `ins == '-' or dels == '-'`, else parse integer insertions/deletions.\n"
            "3. Handle blank lines, malformed input, and zero-change entries cleanly.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import Any, Dict, List\n\n\n"
            "def summarize_git_numstat(lines: List[str]) -> Dict[str, Any]:\n"
            '    """Aggregate git diff --numstat insertions, deletions, and binary files."""\n'
            "    files = 0\n"
            "    ins = 0\n"
            "    dels = 0\n"
            "    bins: List[str] = []\n"
            "    for raw in lines:\n"
            "        parts = raw.split('\\t')\n"
            "        if len(parts) != 3:\n"
            "            continue\n"
            "        a, d, path = parts\n"
            "        files += 1\n"
            "        if a == '-' or d == '-':\n"
            "            bins.append(path)\n"
            "        else:\n"
            "            ins += int(a)\n"
            "            dels += int(d)\n"
            "    return {'files': files, 'insertions': ins, 'deletions': dels, 'binary_files': sorted(bins)}\n"
        ),
    ),
    _mk_fe(
        "fe_drag_snap_grid_nearest",
        "frontend_engineering",
        "Canvas / Diagram Editor Snap-to-Grid & Alignment Guide Finder",
        "Given dragged node rect `(x, y, w, h)`, `grid_step >= 1`, and static sibling rects `[(sx, sy, sw, sh)]`, snap `(x, y)` to nearest multiple of `grid_step`, then check if snapped `x` matches any sibling's left `sx` or center `sx + sw/2` (`y` with `sy` or `sy + sh/2`) within `<= 2px`, snapping exact alignment and returning `(final_x, final_y, guides_hit)`.",
        "snap_node_with_guides",
        [
            "assert snap_node_with_guides((21.0, 41.0, 40.0, 20.0), 10, [(20.0, 100.0, 40.0, 20.0)]) == (20.0, 40.0, ['v:20.0'])",
            "assert snap_node_with_guides((17.0, 34.0, 20.0, 20.0), 10, []) == (20.0, 30.0, [])",
            "assert snap_node_with_guides((51.0, 100.0, 20.0, 20.0), 10, [(50.0, 99.0, 10.0, 10.0)]) == (50.0, 99.0, ['v:50.0', 'h:99.0'])",
            "assert snap_node_with_guides((0.0, 0.0, 10.0, 10.0), 5, []) == (0.0, 0.0, [])",
        ],
        (
            "1. Snap coordinates cleanly to nearest grid multiple `round(val / step) * step`.\n"
            "2. Check vertical guide targets `sx` and horizontal guide targets `sy`: if a sibling edge lies within `<= 2.0px`, lock onto the exact sibling coordinate and record sorted guide tags `'v:...'` / `'h:...'`.\n"
            "3. Handle empty sibling lists and exact grid hits cleanly.\n"
            "4. Complexity: O(N) over sibling nodes and O(1) extra space."
        ),
        (
            "from typing import List, Tuple\n\n"
            "Box = Tuple[float, float, float, float]\n\n\n"
            "def snap_node_with_guides(\n"
            "    node: Box,\n"
            "    grid_step: int,\n"
            "    siblings: List[Box],\n"
            ") -> Tuple[float, float, List[str]]:\n"
            '    """Snap dragged canvas box to grid and magnetic sibling alignment guides."""\n'
            "    x, y, _w, _h = node\n"
            "    st = max(1, int(grid_step))\n"
            "    nx = float(round(x / st) * st)\n"
            "    ny = float(round(y / st) * st)\n"
            "    guides: List[str] = []\n"
            "    for sx, _sy, _sw, _sh in siblings:\n"
            "        if abs(nx - sx) <= 2.0:\n"
            "            nx = float(sx)\n"
            "            guides.append(f'v:{nx}')\n"
            "            break\n"
            "    for _sx, sy, _sw, _sh in siblings:\n"
            "        if abs(ny - sy) <= 2.0:\n"
            "            ny = float(sy)\n"
            "            guides.append(f'h:{ny}')\n"
            "            break\n"
            "    return (nx, ny, guides)\n"
        ),
    ),
    _mk_fe(
        "cli_toml_lite_flat_parser",
        "cli_automation",
        "Minimal TOML Config Parser (Tables `[a.b]`, Arrays, Ints, Bools & Strings)",
        "Parse a clean TOML subset supporting `[section.sub]`, `#` comments, strings `'...'` / `\"...\"`, booleans `true`/`false`, integers, and single-line string/int arrays `[a, b]` into a nested Python `dict[str, Any]`.",
        "parse_toml_lite",
        [
            "txt = '[tool.demo]\\nname = \"forge\"\\nworkers = 4\\nok = true\\ntags = [\"a\", \"b\"]'; assert parse_toml_lite(txt) == {'tool':{'demo':{'name':'forge','workers':4,'ok':True,'tags':['a','b']}}}",
            "assert parse_toml_lite('') == {}",
            "assert parse_toml_lite('k = 10 # comment') == {'k': 10}",
            "assert parse_toml_lite('[a]\\nb = [1, 2, 3]') == {'a': {'b': [1, 2, 3]}}",
        ],
        (
            "1. Maintain `cur_dict` pointer walking dotted `[a.b]` table headers creating nested subdicts via `setdefault`.\n"
            "2. Strip trailing `#` comments safely outside quotes before typing values (`true/false` -> `bool`, integer regex -> `int`, quoted -> `str`, `[...]` -> recursively parsed list).\n"
            "3. Handle top-level keys, empty inputs, and integer/string arrays cleanly.\n"
            "4. Complexity: O(N) time and O(N) nested dict space."
        ),
        (
            "import re\n"
            "from typing import Any, Dict, List\n\n\n"
            "def parse_toml_lite(text: str) -> Dict[str, Any]:\n"
            '    """Parse flat/nested TOML subset with tables, arrays, ints, bools, and strings."""\n'
            "    def strip_comment(s: str) -> str:\n"
            "        in_q = ''\n"
            "        for idx, ch in enumerate(s):\n"
            "            if ch in ('\"', \"'\") and (idx == 0 or s[idx - 1] != '\\\\'):\n"
            "                in_q = '' if in_q == ch else (ch if not in_q else in_q)\n"
            "            elif ch == '#' and not in_q:\n"
            "                return s[:idx]\n"
            "        return s\n\n"
            "    def parse_val(v: str) -> Any:\n"
            "        v = v.strip()\n"
            "        if v == 'true':\n"
            "            return True\n"
            "        if v == 'false':\n"
            "            return False\n"
            "        if re.fullmatch(r'-?\\d+', v):\n"
            "            return int(v)\n"
            "        if len(v) >= 2 and v[0] == v[-1] and v[0] in ('\"', \"'\"):\n"
            "            return v[1:-1]\n"
            "        if v.startswith('[') and v.endswith(']'):\n"
            "            inner = v[1:-1].strip()\n"
            "            return [parse_val(p) for p in inner.split(',') if p.strip()] if inner else []\n"
            "        return v\n\n"
            "    root: Dict[str, Any] = {}\n"
            "    cur: Dict[str, Any] = root\n"
            "    for raw in text.splitlines():\n"
            "        line = strip_comment(raw).strip()\n"
            "        if not line:\n"
            "            continue\n"
            "        if line.startswith('[') and line.endswith(']'):\n"
            "            cur = root\n"
            "            for seg in line[1:-1].split('.'):\n"
            "                cur = cur.setdefault(seg.strip(), {})\n"
            "        elif '=' in line:\n"
            "            k, _, val = line.partition('=')\n"
            "            cur[k.strip()] = parse_val(val)\n"
            "    return root\n"
        ),
    ),
    _mk_fe(
        "fe_virtual_dom_classnames_builder",
        "frontend_engineering",
        "Frontend `clsx` / `classNames` Utility with Deduplication",
        "Implement `build_class_list(*args: Any) -> str` accepting strings, nested lists/tuples, and `{class_name: bool}` dicts, flattening truthy class names (splitting space-separated strings), deduplicating while keeping first-seen order, and joining with `' '`.",
        "build_class_list",
        [
            "assert build_class_list('btn', ['btn-primary', {'disabled': False, 'active': True}], 'btn') == 'btn btn-primary active'",
            "assert build_class_list(None, False, '', {'x': 0}) == ''",
            "assert build_class_list('a b', ['b c']) == 'a b c'",
            "assert build_class_list({'p-4': True, 'hidden': False}) == 'p-4'",
        ],
        (
            "1. Recursively traverse arbitrary `str`, `list`/`tuple`, and `dict` inputs ignoring falsy values (`None`, `False`, `0`, `''`).\n"
            "2. Split multi-class strings on whitespace and deduplicate via an insertion-ordered `seen` set (`dict.fromkeys` semantics) so repeated utilities like `'btn'` emit once.\n"
            "3. Handle nested dicts inside lists cleanly.\n"
            "4. Complexity: O(T) total tokens and O(T) output space."
        ),
        (
            "from typing import Any, List, Set\n\n\n"
            "def build_class_list(*args: Any) -> str:\n"
            '    """Flatten, filter truthy, and deduplicate CSS class tokens like clsx."""\n'
            "    out: List[str] = []\n"
            "    seen: Set[str] = set()\n\n"
            "    def walk(item: Any) -> None:\n"
            "        if not item:\n"
            "            return\n"
            "        if isinstance(item, str):\n"
            "            for tok in item.split():\n"
            "                if tok not in seen:\n"
            "                    seen.add(tok)\n"
            "                    out.append(tok)\n"
            "        elif isinstance(item, (list, tuple)):\n"
            "            for sub in item:\n"
            "                walk(sub)\n"
            "        elif isinstance(item, dict):\n"
            "            for k, cond in item.items():\n"
            "                if cond:\n"
            "                    walk(str(k))\n\n"
            "    for a in args:\n"
            "        walk(a)\n"
            "    return ' '.join(out)\n"
        ),
    ),
    _mk_fe(
        "fe_debounce_batch_raf_frame_budget",
        "frontend_engineering",
        "Animation Frame Budget Scheduler (16.6ms Cap with Priority Queuing)",
        "Given pending UI micro-tasks `tasks: list[tuple[int, str, float]]` `(priority, task_id, est_ms)` and frame budget `budget_ms = 16.0`, schedule highest-priority (lowest `priority` int, tie-breaking by `task_id`) tasks fitting within `budget_ms` (always running at least 1 task if the queue is non-empty so oversized tasks never starve forever!). Return `(ran_ids_this_frame, deferred_ids)`.",
        "schedule_raf_frame_budget",
        [
            "assert schedule_raf_frame_budget([(1,'paint',6.0),(0,'input',4.0),(2,'analytics',10.0)], 16.0) == (['input','paint'], ['analytics'])",
            "assert schedule_raf_frame_budget([(0,'heavy',25.0),(1,'light',2.0)], 16.0) == (['heavy'], ['light'])",
            "assert schedule_raf_frame_budget([], 16.0) == ([], [])",
            "assert schedule_raf_frame_budget([(0,'a',8.0),(1,'b',8.0)], 16.0) == (['a','b'], [])",
        ],
        (
            "1. Sort tasks by `(priority, task_id)` so user input (`priority=0`) always outranks background analytics.\n"
            "2. Starvation-prevention invariant: ALWAYS run at least the top-priority task even if `est_ms > budget_ms`, then greedily run subsequent tasks while `used + est_ms <= budget_ms`.\n"
            "3. Partition remaining tasks into `deferred`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def schedule_raf_frame_budget(\n"
            "    tasks: List[Tuple[int, str, float]],\n"
            "    budget_ms: float = 16.0,\n"
            ") -> Tuple[List[str], List[str]]:\n"
            '    """Schedule prioritized UI tasks within a single animation frame budget without starvation."""\n'
            "    if not tasks:\n"
            "        return ([], [])\n"
            "    ordered = sorted(tasks, key=lambda t: (t[0], t[1]))\n"
            "    ran: List[str] = []\n"
            "    deferred: List[str] = []\n"
            "    used = 0.0\n"
            "    for idx, (_p, tid, est) in enumerate(ordered):\n"
            "        if idx == 0 or used + est <= budget_ms + 1e-9:\n"
            "            ran.append(tid)\n"
            "            used += est\n"
            "        else:\n"
            "            deferred.append(tid)\n"
            "    return (ran, deferred)\n"
        ),
    ),
    _mk_fe(
        "cli_ps_path_glob_to_zip_layout",
        "cli_automation",
        "Static Asset Packager Audit: Validate Offline Flat-Root Bundle & Zero Forbidden Files",
        "Given archive file paths `entries: list[str]`, enforce offline bundle packaging rules: (1) `'index.html'` must exist at archive root (not nested in a subdir!), (2) reject any `'..'` traversal, `'\\\\'` backslash, `.git/` entry, `.env` file, or `.zip` nested archive. Return `(valid, sorted_violation_messages)`.",
        "audit_offline_bundle_entries",
        [
            "assert audit_offline_bundle_entries(['index.html', 'assets/app.js']) == (True, [])",
            "assert audit_offline_bundle_entries(['dist/index.html', '.env']) == (False, ['FORBIDDEN:.env', 'MISSING_ROOT_INDEX'])",
            "assert audit_offline_bundle_entries(['index.html', '../secret.txt']) == (False, ['PATH_TRAVERSAL:../secret.txt'])",
            "assert audit_offline_bundle_entries([]) == (False, ['MISSING_ROOT_INDEX'])",
        ],
        (
            "1. Web/mini-tool containers require `index.html` at exact root (`'index.html' in entries`), rejecting nested `dist/index.html` archives.\n"
            "2. Scan every entry for backslashes (`BACKSLASH`), `..` segments (`PATH_TRAVERSAL`), `.git/` paths, `.env` secrets, or nested `.zip` bundles (`FORBIDDEN`).\n"
            "3. Return deterministic sorted errors alongside boolean pass flag.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import List, Tuple\n\n\n"
            "def audit_offline_bundle_entries(entries: List[str]) -> Tuple[bool, List[str]]:\n"
            '    """Validate offline static bundle entry paths against flat-root and security rules."""\n'
            "    errs: List[str] = []\n"
            "    if 'index.html' not in entries:\n"
            "        errs.append('MISSING_ROOT_INDEX')\n"
            "    for e in entries:\n"
            "        if '\\\\' in e:\n"
            "            errs.append(f'BACKSLASH:{e}')\n"
            "        segs = e.replace('\\\\', '/').split('/')\n"
            "        if '..' in segs:\n"
            "            errs.append(f'PATH_TRAVERSAL:{e}')\n"
            "        low = e.lower()\n"
            "        if '.git' in segs or low.endswith(('.env', '.zip')) or '/.env' in low:\n"
            "            errs.append(f'FORBIDDEN:{e}')\n"
            "    errs.sort()\n"
            "    return (len(errs) == 0, errs)\n"
        ),
    ),
    _mk_fe(
        "fe_virtual_tree_flatten_visible",
        "frontend_engineering",
        "Collapsible Tree View Flattener (Depth + Visible Rows Given Expanded Set)",
        "Given tree nodes `nodes: dict[str, list[str]]` (`parent_id -> ordered_children`), `root: str`, and `expanded: set[str]`, emit visible flattened rows `[(node_id, depth)]` via pre-order DFS descending into children ONLY when `node_id in expanded`.",
        "flatten_visible_tree",
        [
            "t = {'r':['a','b'], 'a':['a1','a2'], 'b':['b1']}; assert flatten_visible_tree(t, 'r', {'r','a'}) == [('r',0),('a',1),('a1',2),('a2',2),('b',1)]",
            "t = {'r':['a','b'], 'a':['a1']}; assert flatten_visible_tree(t, 'r', set()) == [('r',0)]",
            "assert flatten_visible_tree({}, 'r', {'r'}) == [('r',0)]",
            "t = {'r':['a'], 'a':['r']}; assert flatten_visible_tree(t, 'r', {'r','a'}) == [('r',0),('a',1)]",
        ],
        (
            "1. Pre-order DFS starting at `(root, 0)` records every visible node immediately.\n"
            "2. Guard cycles with a `visited` set and expand `nodes.get(u, [])` strictly when `u in expanded`.\n"
            "3. Handle collapsed roots (`expanded = set()`) and leaf roots cleanly.\n"
            "4. Complexity: O(visible_nodes) time and O(depth) stack space."
        ),
        (
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def flatten_visible_tree(\n"
            "    nodes: Dict[str, List[str]],\n"
            "    root: str,\n"
            "    expanded: Set[str],\n"
            ") -> List[Tuple[str, int]]:\n"
            '    """Flatten collapsible UI tree into visible (node_id, depth) rows."""\n'
            "    out: List[Tuple[str, int]] = []\n"
            "    seen: Set[str] = set()\n\n"
            "    def dfs(u: str, d: int) -> None:\n"
            "        if u in seen:\n"
            "            return\n"
            "        seen.add(u)\n"
            "        out.append((u, d))\n"
            "        if u in expanded:\n"
            "            for ch in nodes.get(u, []):\n"
            "                dfs(ch, d + 1)\n\n"
            "    dfs(root, 0)\n"
            "    return out\n"
        ),
    ),
    _mk_fe(
        "cli_exit_status_retry_classify",
        "cli_automation",
        "HTTP/CLI Retry Classifier (`429/502/503/504` + `Retry-After` Seconds Cap)",
        "Given HTTP `status_code: int`, optional `retry_after_header: str | None`, `attempt: int`, and `max_cap_sec: float = 30.0`, decide whether to retry (`status_code in {429, 502, 503, 504}`), returning `(should_retry, min(max_cap_sec, delay_sec))` preferring valid integer `Retry-After` over exponential `2 ** attempt`.",
        "classify_http_retry",
        [
            "assert classify_http_retry(429, '12', 0, 30.0) == (True, 12.0)",
            "assert classify_http_retry(503, '120', 1, 30.0) == (True, 30.0)",
            "assert classify_http_retry(400, '5', 0, 30.0) == (False, 0.0)",
            "assert classify_http_retry(502, None, 2, 30.0) == (True, 4.0)",
        ],
        (
            "1. Only transient statuses (`429`, `502`, `503`, `504`) justify retrying; permanent client errors (`400`, `401`, `403`, `404`) must fail fast.\n"
            "2. Honor numeric `Retry-After` headers when present and non-negative, falling back to `2.0 ** attempt` and clamping strictly to `max_cap_sec`.\n"
            "3. Handle malformed `Retry-After` strings cleanly.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        (
            "from typing import Optional, Tuple\n\n\n"
            "def classify_http_retry(\n"
            "    status_code: int,\n"
            "    retry_after: Optional[str],\n"
            "    attempt: int,\n"
            "    max_cap_sec: float = 30.0,\n"
            ") -> Tuple[bool, float]:\n"
            '    """Classify retryable HTTP errors and compute capped Retry-After/backoff delay."""\n'
            "    if status_code not in (429, 502, 503, 504):\n"
            "        return (False, 0.0)\n"
            "    delay = float(2 ** max(0, attempt))\n"
            "    if retry_after is not None and retry_after.strip().isdigit():\n"
            "        delay = float(int(retry_after.strip()))\n"
            "    return (True, min(max_cap_sec, max(0.0, delay)))\n"
        ),
    ),
    _mk_fe(
        "fe_css_shorthand_margin_expand",
        "frontend_engineering",
        "CSS Box-Model 1/2/3/4-Value Shorthand Expander (`top, right, bottom, left`)",
        "Implement `expand_css_box_shorthand(spec: str) -> tuple[str, str, str, str]` expanding 1-value (`A -> A,A,A,A`), 2-value (`A B -> A,B,A,B`), 3-value (`A B C -> A,B,C,B`), and 4-value (`A B C D`) margin/padding strings.",
        "expand_css_box_shorthand",
        [
            "assert expand_css_box_shorthand('12px') == ('12px', '12px', '12px', '12px')",
            "assert expand_css_box_shorthand('10px 20px') == ('10px', '20px', '10px', '20px')",
            "assert expand_css_box_shorthand('4px 8px 12px') == ('4px', '8px', '12px', '8px')",
            "assert expand_css_box_shorthand('1px 2px 3px 4px') == ('1px', '2px', '3px', '4px')",
        ],
        (
            "1. CSS Box Model follows clockwise `(top, right, bottom, left)` expansion.\n"
            "2. Split tokens on whitespace: 1 token applies to all 4 sides; 2 tokens set vertical/horizontal; 3 tokens set `top, horizontal, bottom`; 4 tokens map directly.\n"
            "3. Raise `ValueError` on empty or >4-token invalid declarations.\n"
            "4. Complexity: O(L) time and O(1) space."
        ),
        (
            "from typing import Tuple\n\n\n"
            "def expand_css_box_shorthand(spec: str) -> Tuple[str, str, str, str]:\n"
            '    """Expand CSS 1..4 token margin/padding shorthand into (top, right, bottom, left)."""\n'
            "    parts = spec.split()\n"
            "    if len(parts) == 1:\n"
            "        return (parts[0], parts[0], parts[0], parts[0])\n"
            "    if len(parts) == 2:\n"
            "        return (parts[0], parts[1], parts[0], parts[1])\n"
            "    if len(parts) == 3:\n"
            "        return (parts[0], parts[1], parts[2], parts[1])\n"
            "    if len(parts) == 4:\n"
            "        return (parts[0], parts[1], parts[2], parts[3])\n"
            "    raise ValueError(f'Invalid box shorthand: {spec!r}')\n"
        ),
    ),
    _mk_fe(
        "cli_table_diff_two_dicts",
        "cli_automation",
        "Nested JSON/YAML Config Diff Reporter (`ADDED`, `REMOVED`, `CHANGED` Dotted Paths)",
        "Recursively diff two nested JSON-compatible dicts `old` and `new`, returning sorted `[('ADDED'|'REMOVED'|'CHANGED', dotted_path)]` entries (comparing non-dict values directly including lists).",
        "diff_nested_configs",
        [
            "o = {'a':{'x':1,'y':2},'old':9}; n = {'a':{'x':1,'y':3},'new':4}; assert diff_nested_configs(o, n) == [('ADDED','new'),('CHANGED','a.y'),('REMOVED','old')]",
            "assert diff_nested_configs({'a':{'b':1}}, {'a':{'b':1}}) == []",
            "assert diff_nested_configs({}, {'k':1}) == [('ADDED', 'k')]",
            "assert diff_nested_configs({'a':{'x':1}}, {'a': 5}) == [('CHANGED', 'a')]",
        ],
        (
            "1. Walk union of keys at each dict level constructing dotted paths (`prefix + '.' + key`).\n"
            "2. If key is missing in `old` -> `'ADDED'`; missing in `new` -> `'REMOVED'`; if BOTH values are dicts -> recurse; otherwise emit `'CHANGED'` whenever `old[k] != new[k]` or `type(old[k]) is not type(new[k])` (so `1` vs `True` isn't conflated!).\n"
            "3. Sort final `(kind, path)` tuples deterministically.\n"
            "4. Complexity: O(|old| + |new|) time and recursion depth space."
        ),
        (
            "from typing import Any, Dict, List, Tuple\n\n\n"
            "def diff_nested_configs(\n"
            "    old: Dict[str, Any],\n"
            "    new: Dict[str, Any],\n"
            "    prefix: str = '',\n"
            ") -> List[Tuple[str, str]]:\n"
            '    """Recursively diff two nested dicts into sorted (status, dotted_path) entries."""\n'
            "    out: List[Tuple[str, str]] = []\n"
            "    for k in sorted(set(old) | set(new)):\n"
            "        p = f'{prefix}.{k}' if prefix else k\n"
            "        if k not in old:\n"
            "            out.append(('ADDED', p))\n"
            "        elif k not in new:\n"
            "            out.append(('REMOVED', p))\n"
            "        elif isinstance(old[k], dict) and isinstance(new[k], dict):\n"
            "            out.extend(diff_nested_configs(old[k], new[k], p))\n"
            "        elif old[k] != new[k] or type(old[k]) is not type(new[k]):\n"
            "            out.append(('CHANGED', p))\n"
            "    out.sort()\n"
            "    return out\n"
        ),
    ),
    _mk_fe(
        "fe_keyboard_shortcut_conflict_audit",
        "frontend_engineering",
        "UI Hotkey Registry Conflict & Shadowing Detector",
        "Given `(scope, shortcut_spec, action_id)` bindings (where `'global'` collides with ANY scope, and same-scope duplicates collide), normalize shortcuts (`Ctrl+K` == `ctrl+k`) and return sorted colliding shortcut descriptions `[(normalized_shortcut, sorted_action_ids)]`.",
        "detect_hotkey_collisions",
        [
            "b = [('global','ctrl+k','palette'),('editor','Ctrl+K','comment')]; assert detect_hotkey_collisions(b) == [('Ctrl+K', ['comment', 'palette'])]",
            "b = [('editor','ctrl+k','a'),('modal','ctrl+k','b')]; assert detect_hotkey_collisions(b) == []",
            "assert detect_hotkey_collisions([]) == []",
            "b = [('s','shift+a','x'),('s','Shift+A','y')]; assert detect_hotkey_collisions(b) == [('Shift+A', ['x', 'y'])]",
        ],
        (
            "1. Canonicalize shortcut combos to `Ctrl+Shift+Alt+Meta+Key` order so `'shift+ctrl+k'` matches `'Ctrl+Shift+K'`.\n"
            "2. Check pairs of bindings sharing the same normalized shortcut: two actions conflict iff their scopes are equal OR at least one is `'global'`!\n"
            "3. Aggregate colliding `action_id`s per normalized shortcut and sort deterministically.\n"
            "4. Complexity: O(N^2) or O(N log N) time and O(N) space."
        ),
        (
            "from collections import defaultdict\n"
            "from typing import Dict, List, Set, Tuple\n\n\n"
            "def detect_hotkey_collisions(bindings: List[Tuple[str, str, str]]) -> List[Tuple[str, List[str]]]:\n"
            '    """Detect hotkey collisions within the same scope or against global scope."""\n'
            "    alias = {'ctrl':'Ctrl','control':'Ctrl','shift':'Shift','alt':'Alt','option':'Alt','meta':'Meta','cmd':'Meta'}\n"
            "    def norm(sp: str) -> str:\n"
            "        mods: Set[str] = set()\n"
            "        key = ''\n"
            "        for raw in sp.split('+'):\n"
            "            t = raw.strip()\n"
            "            if t.lower() in alias:\n"
            "                mods.add(alias[t.lower()])\n"
            "            elif t:\n"
            "                key = t.upper() if len(t) == 1 else (t[0].upper() + t[1:])\n"
            "        return '+'.join([m for m in ('Ctrl','Shift','Alt','Meta') if m in mods] + ([key] if key else []))\n\n"
            "    by_key: Dict[str, List[Tuple[str, str]]] = defaultdict(list)\n"
            "    for sc, sp, aid in bindings:\n"
            "        by_key[norm(sp)].append((sc, aid))\n"
            "    conflicts: List[Tuple[str, List[str]]] = []\n"
            "    for nk in sorted(by_key):\n"
            "        entries = by_key[nk]\n"
            "        bad: Set[str] = set()\n"
            "        for i in range(len(entries)):\n"
            "            for j in range(i + 1, len(entries)):\n"
            "                s1, a1 = entries[i]\n"
            "                s2, a2 = entries[j]\n"
            "                if s1 == s2 or s1 == 'global' or s2 == 'global':\n"
            "                    bad.add(a1)\n"
            "                    bad.add(a2)\n"
            "        if bad:\n"
            "            conflicts.append((nk, sorted(bad)))\n"
            "    return conflicts\n"
        ),
    ),
    _mk_fe(
        "cli_regex_word_boundary_redactor_csv_mask",
        "cli_automation",
        "CLI Table PII Column Masker (Mask Specified Named Columns in Row Dicts)",
        "Given tabular `rows: list[dict[str, str]]` and `mask_cols: set[str]`, mask non-empty values in matching columns (case-insensitive) keeping only the last 2 chars visible (`'****' + val[-2:]`, or `'****'` if `len <= 2`), returning new dicts without mutating input.",
        "mask_sensitive_columns",
        [
            "assert mask_sensitive_columns([{'Email':'ada@x.io','Role':'dev'}], {'email'}) == [{'Email':'****io','Role':'dev'}]",
            "assert mask_sensitive_columns([{'Pin':'42'}], {'pin'}) == [{'Pin':'****'}]",
            "assert mask_sensitive_columns([{'Email':''}], {'email'}) == [{'Email':''}]",
            "assert mask_sensitive_columns([], {'email'}) == []",
        ],
        (
            "1. Pre-lowercase `mask_cols` once so matching works across `'Email'`/`'email'`/`'EMAIL'` columns consistently.\n"
            "2. Preserve empty strings `''` as empty rather than falsely filling `'****'`, and expose only `val[-2:]` when `len(val) > 2`.\n"
            "3. Construct fresh dict copies so caller row lists remain immutable.\n"
            "4. Complexity: O(R * C) time and O(R * C) space."
        ),
        (
            "from typing import Dict, List, Set\n\n\n"
            "def mask_sensitive_columns(rows: List[Dict[str, str]], mask_cols: Set[str]) -> List[Dict[str, str]]:\n"
            '    """Mask sensitive columns in tabular row dicts keeping at most last 2 chars."""\n'
            "    targets = {c.lower() for c in mask_cols}\n"
            "    out: List[Dict[str, str]] = []\n"
            "    for r in rows:\n"
            "        nr: Dict[str, str] = {}\n"
            "        for k, v in r.items():\n"
            "            if k.lower() in targets and v != '':\n"
            "                nr[k] = ('****' + v[-2:]) if len(v) > 2 else '****'\n"
            "            else:\n"
            "                nr[k] = v\n"
            "        out.append(nr)\n"
            "    return out\n"
        ),
    ),
    _mk_fe(
        "fe_url_slug_unicode_safe",
        "frontend_engineering",
        "URL-Safe ASCII Slug Generator with Collision Counter Deduplication",
        "Given `titles: list[str]`, convert each into lowercase ASCII slug replacing non-`[a-z0-9]` runs with `'-'` and trimming edge hyphens (defaulting empty to `'item'`). If a slug already appeared, append `-2`, `-3`, ... ensuring every emitted slug is globally unique!",
        "generate_unique_slugs",
        [
            "assert generate_unique_slugs(['Hello World!', 'hello-world', 'Hello   World']) == ['hello-world', 'hello-world-2', 'hello-world-3']",
            "assert generate_unique_slugs(['!!!', '---']) == ['item', 'item-2']",
            "assert generate_unique_slugs([]) == []",
            "assert generate_unique_slugs(['API v2', 'API v2 2']) == ['api-v2', 'api-v2-2']",
        ],
        (
            "1. Lowercase and normalize non-alphanumeric runs via `re.sub(r'[^a-z0-9]+', '-', s).strip('-') or 'item'`.\n"
            "2. Check `used: set[str]` rather than just counting base occurrences! Why? Because `['API v2', 'API v2 2', 'API v2']` produces `'api-v2'`, `'api-v2-2'`, so the third item MUST skip `-2` and pick `-3`!\n"
            "3. Probe `f'{base}-{k}'` with incrementing `k >= 2` until free.\n"
            "4. Complexity: O(N * L) time and O(N) slug set space."
        ),
        (
            "import re\n"
            "from typing import List, Set\n\n\n"
            "def generate_unique_slugs(titles: List[str]) -> List[str]:\n"
            '    """Generate collision-free lowercase URL slugs from a sequence of titles."""\n'
            "    used: Set[str] = set()\n"
            "    out: List[str] = []\n"
            "    for t in titles:\n"
            "        base = re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-') or 'item'\n"
            "        cand = base\n"
            "        k = 2\n"
            "        while cand in used:\n"
            "            cand = f'{base}-{k}'\n"
            "            k += 1\n"
            "        used.add(cand)\n"
            "        out.append(cand)\n"
            "    return out\n"
        ),
    ),
    _mk_fe(
        "cli_ps_split_pipeline_segments",
        "cli_automation",
        "Shell Pipeline Tokenizer: Split on Unquoted `|` Respecting Single/Double Quotes",
        "Split a CLI command string `cmd: str` into trimmed pipeline stages on unquoted `|` characters while ignoring `|` inside `'...'` or `\"...\"` (and honoring `\\|` / `` `| `` escapes), returning `list[str]`.",
        "split_shell_pipeline",
        [
            "assert split_shell_pipeline('cat app.log | grep \"ERR|WARN\" | wc -l') == ['cat app.log', 'grep \"ERR|WARN\"', 'wc -l']",
            "assert split_shell_pipeline(\"echo 'a|b' | sort\") == [\"echo 'a|b'\", 'sort']",
            "assert split_shell_pipeline('') == []",
            "assert split_shell_pipeline(r'rg a\\|b file.txt | head') == [r'rg a\\|b file.txt', 'head']",
        ],
        (
            "1. Naive `cmd.split('|')` corrupts regex alternations like `grep \"ERR|WARN\"` inside quotes!\n"
            "2. Scan character-by-character tracking single/double quote state and `\\` / `` ` `` escape characters outside quotes.\n"
            "3. Emit stripped segments at each unquoted `|` and trailing remainder cleanly.\n"
            "4. Complexity: O(L) time and O(L) space."
        ),
        (
            "from typing import List\n\n\n"
            "def split_shell_pipeline(cmd: str) -> List[str]:\n"
            '    """Split command string on unquoted pipe | characters."""\n'
            "    if not cmd.strip():\n"
            "        return []\n"
            "    parts: List[str] = []\n"
            "    buf: List[str] = []\n"
            "    in_sq = False\n"
            "    in_dq = False\n"
            "    i = 0\n"
            "    while i < len(cmd):\n"
            "        ch = cmd[i]\n"
            "        if not in_sq and ch in ('\\\\', '`') and i + 1 < len(cmd):\n"
            "            buf.append(cmd[i:i + 2])\n"
            "            i += 2\n"
            "            continue\n"
            "        if ch == \"'\" and not in_dq:\n"
            "            in_sq = not in_sq\n"
            "            buf.append(ch)\n"
            "        elif ch == '\"' and not in_sq:\n"
            "            in_dq = not in_dq\n"
            "            buf.append(ch)\n"
            "        elif ch == '|' and not in_sq and not in_dq:\n"
            "            parts.append(''.join(buf).strip())\n"
            "            buf.clear()\n"
            "        else:\n"
            "            buf.append(ch)\n"
            "        i += 1\n"
            "    parts.append(''.join(buf).strip())\n"
            "    return [p for p in parts if p]\n"
        ),
    ),
    _mk_fe(
        "fe_keyboard_navigation_grid_2d",
        "frontend_engineering",
        "2D Grid Keyboard Focus Matrix (Ragged Rows + Arrow Clamp)",
        "Given ragged 2D matrix of button IDs `rows: list[list[str]]`, starting `(r, c)`, and arrow directions `keys: list[str]` (`'Up'|'Down'|'Left'|'Right'`), move cleanly clamping horizontal column `c` when transitioning onto shorter rows (`min(c, len(row) - 1)`), returning `(final_r, final_c, final_id_or_none)`.",
        "navigate_2d_focus_grid",
        [
            "g = [['a','b','c'], ['d'], ['e','f']]; assert navigate_2d_focus_grid(g, 0, 2, ['Down', 'Down']) == (2, 1, 'f')",
            "g = [['a','b'], ['c']]; assert navigate_2d_focus_grid(g, 0, 0, ['Up', 'Left']) == (0, 0, 'a')",
            "assert navigate_2d_focus_grid([], 0, 0, ['Down']) == (0, 0, None)",
            "g = [['x','y']]; assert navigate_2d_focus_grid(g, 0, 0, ['Right', 'Right']) == (0, 1, 'y')",
        ],
        (
            "1. Ragged toolbar/grid focus invariant: remember the user's preferred column (`pref_c`) across vertical moves through narrow rows (`['d']`), clamping ONLY for lookup (`min(pref_c, len(rows[r]) - 1)`), while updating `pref_c` on horizontal Left/Right moves!\n"
            "2. Clamp row indices to `[0, len(rows) - 1]` and column indices to `[0, len(rows[r]) - 1]`.\n"
            "3. Handle empty grids returning `(0, 0, None)`.\n"
            "4. Complexity: O(K) keysteps and O(1) space."
        ),
        (
            "from typing import List, Optional, Tuple\n\n\n"
            "def navigate_2d_focus_grid(\n"
            "    rows: List[List[str]],\n"
            "    start_r: int,\n"
            "    start_c: int,\n"
            "    keys: List[str],\n"
            ") -> Tuple[int, int, Optional[str]]:\n"
            '    """Navigate ragged 2D focus grid preserving preferred column across narrow rows."""\n'
            "    non_empty = [row for row in rows if row]\n"
            "    if not non_empty:\n"
            "        return (0, 0, None)\n"
            "    r = min(len(non_empty) - 1, max(0, start_r))\n"
            "    pref_c = min(len(non_empty[r]) - 1, max(0, start_c))\n"
            "    c = pref_c\n"
            "    for k in keys:\n"
            "        if k == 'Up' and r > 0:\n"
            "            r -= 1\n"
            "            c = min(pref_c, len(non_empty[r]) - 1)\n"
            "        elif k == 'Down' and r + 1 < len(non_empty):\n"
            "            r += 1\n"
            "            c = min(pref_c, len(non_empty[r]) - 1)\n"
            "        elif k == 'Left' and c > 0:\n"
            "            c -= 1\n"
            "            pref_c = c\n"
            "        elif k == 'Right' and c + 1 < len(non_empty[r]):\n"
            "            c += 1\n"
            "            pref_c = c\n"
            "    return (r, c, non_empty[r][c])\n"
        ),
    ),
    _mk_fe(
        "cli_checksum_manifest_verifier",
        "cli_automation",
        "SHA-256 Checksum Manifest Verifier (`sha256sum -c` Semantics)",
        "Given `manifest_lines: list[str]` (`'<64-hex>  <filename>'`) and actual file digests `actual_hashes: dict[str, str]`, return `{'ok': sorted_ok, 'mismatch': sorted_bad, 'missing': sorted_missing, 'passed': bool(not bad and not missing)}`.",
        "verify_sha256_manifest",
        [
            "res = verify_sha256_manifest(['abc  a.bin', 'def  b.bin', '111  c.bin'], {'a.bin':'ABC', 'b.bin':'wrong'}); assert res == {'ok':['a.bin'],'mismatch':['b.bin'],'missing':['c.bin'],'passed':False}",
            "assert verify_sha256_manifest(['deadbeef  x.zip'], {'x.zip':'deadbeef'})['passed'] is True",
            "assert verify_sha256_manifest([], {}) == {'ok':[],'mismatch':[],'missing':[],'passed':True}",
            "assert verify_sha256_manifest(['# comment', ''], {})['passed'] is True",
        ],
        (
            "1. Parse `<digest>  <filename>` (`split(None, 1)`) ignoring blank/comment lines and normalizing hexadecimal digests lowercase for case-insensitive comparison.\n"
            "2. Strip optional leading `'*'` binary-mode flag on filenames (`sha256sum` convention), then categorize into `ok`, `mismatch`, or `missing`.\n"
            "3. Verify zero mismatches and zero missing files for `passed=True`.\n"
            "4. Complexity: O(N log N) time and O(N) space."
        ),
        (
            "from typing import Any, Dict, List\n\n\n"
            "def verify_sha256_manifest(\n"
            "    manifest_lines: List[str],\n"
            "    actual_hashes: Dict[str, str],\n"
            ") -> Dict[str, Any]:\n"
            '    """Verify sha256sum manifest lines against computed file digest dictionary."""\n'
            "    ok: List[str] = []\n"
            "    bad: List[str] = []\n"
            "    missing: List[str] = []\n"
            "    for raw in manifest_lines:\n"
            "        line = raw.strip()\n"
            "        if not line or line.startswith('#'):\n"
            "            continue\n"
            "        parts = line.split(None, 1)\n"
            "        if len(parts) != 2:\n"
            "            continue\n"
            "        exp, fname = parts[0].lower(), parts[1].lstrip('*')\n"
            "        if fname not in actual_hashes:\n"
            "            missing.append(fname)\n"
            "        elif actual_hashes[fname].lower() == exp:\n"
            "            ok.append(fname)\n"
            "        else:\n"
            "            bad.append(fname)\n"
            "    return {'ok': sorted(ok), 'mismatch': sorted(bad), 'missing': sorted(missing), 'passed': not bad and not missing}\n"
        ),
    ),
]
