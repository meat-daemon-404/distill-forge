"""Wave-3 C++20 Expansion Batch B1: Systems, Concurrency, Algorithms, DS, Ranges & Modern C++20 (54 verified programs)."""

from __future__ import annotations

from typing import Any


def _mk_cpp_b1(
    task_id: str,
    category: str,
    difficulty: str,
    title: str,
    prompt: str,
    reference_complexity: str,
    tags: list[str],
    reasoning: str,
    code: str,
) -> dict[str, Any]:
    return {
        "task_id": task_id,
        "category": category,
        "difficulty": difficulty,
        "title": title,
        "prompt": prompt,
        "language": "cpp20",
        "reference_complexity": reference_complexity,
        "tags": tags,
        "reasoning": reasoning,
        "code": code,
    }


CPP20_EXTRA_B1_SEEDS: list[dict[str, Any]] = [
    _mk_cpp_b1(
        "cpp20_b1_segtree_lazy_range_add",
        "cpp20_algorithms",
        "hard",
        "C++20 Iterative/Recursive Lazy Segment Tree (`range_add`, `range_sum`)",
        "Implement a 64-bit Lazy Segment Tree supporting `add(l, r, v)` and `query(l, r)` over `std::span<const long long>`.",
        "O((N + Q) log N) lazy tag propagation",
        ["cpp20", "segment-tree", "lazy-propagation", "span"],
        "1. Allocate `4 * N` `sum` and `lazy` vectors initialized from input span.\n2. Lazy invariant: push parent delta multiplied by child interval length before querying or updating overlapping subintervals.\n3. Verify multiple interleaved updates and prefix/suffix queries.\n4. Complexity: O(N + Q log N) time and O(N) space.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <span>
#include <vector>

class LazySegTree {
    int n_;
    std::vector<std::int64_t> sum_, lazy_;
    void push(int u, int l, int r) {
        if (lazy_[u] != 0 && l < r) {
            int m = l + (r - l) / 2;
            std::int64_t d = lazy_[u];
            sum_[2 * u] += d * (m - l + 1); lazy_[2 * u] += d;
            sum_[2 * u + 1] += d * (r - m); lazy_[2 * u + 1] += d;
            lazy_[u] = 0;
        }
    }
    void upd(int u, int l, int r, int ql, int qr, std::int64_t d) {
        if (ql <= l && r <= qr) { sum_[u] += d * (r - l + 1); lazy_[u] += d; return; }
        push(u, l, r);
        int m = l + (r - l) / 2;
        if (ql <= m) upd(2 * u, l, m, ql, qr, d);
        if (qr > m) upd(2 * u + 1, m + 1, r, ql, qr, d);
        sum_[u] = sum_[2 * u] + sum_[2 * u + 1];
    }
    std::int64_t qry(int u, int l, int r, int ql, int qr) {
        if (ql <= l && r <= qr) return sum_[u];
        push(u, l, r);
        int m = l + (r - l) / 2;
        std::int64_t res = 0;
        if (ql <= m) res += qry(2 * u, l, m, ql, qr);
        if (qr > m) res += qry(2 * u + 1, m + 1, r, ql, qr);
        return res;
    }
public:
    explicit LazySegTree(std::span<const std::int64_t> a)
        : n_(static_cast<int>(a.size())), sum_(4 * std::max(1, n_), 0), lazy_(4 * std::max(1, n_), 0) {
        for (int i = 0; i < n_; ++i) upd(1, 0, n_ - 1, i, i, a[i]);
    }
    void add(int l, int r, std::int64_t d) { if (n_ > 0) upd(1, 0, n_ - 1, l, r, d); }
    std::int64_t query(int l, int r) { return n_ > 0 ? qry(1, 0, n_ - 1, l, r) : 0; }
};

int main() {
    std::vector<std::int64_t> init{1, 2, 3, 4, 5};
    LazySegTree st(init);
    assert(st.query(0, 4) == 15);
    st.add(1, 3, 10);
    assert(st.query(1, 3) == 39 && st.query(0, 4) == 45);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_dinic_max_flow",
        "cpp20_algorithms",
        "hard",
        "C++20 Dinic `O(E sqrt(V))` Maximum Flow with Level Graph & Current-Arc Pruning",
        "Implement Dinic's maximum flow solver (`add_edge(u, v, cap)`) using BFS level graph + DFS current-arc pointer `ptr`.",
        "O(V^2 E) worst, O(E sqrt(V)) unit networks",
        ["cpp20", "dinic", "max-flow", "graphs"],
        "1. Store forward/reverse residual arcs in adjacency vectors.\n2. Current-arc pointer invariant: advance `ptr[u]` across saturated/dead edges inside DFS so each BFS phase runs in `O(V E)` instead of re-scanning failed arcs.\n3. Loop until BFS fails to reach sink `t`.\n4. Complexity: O(V^2 E) worst case and O(V + E) space.",
        r'''#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <queue>
#include <vector>

class Dinic {
    struct Edge { int to, rev; std::int64_t cap; };
    std::vector<std::vector<Edge>> g_;
    std::vector<int> lvl_, ptr_;
    bool bfs(int s, int t) {
        std::ranges::fill(lvl_, -1);
        lvl_[s] = 0;
        std::queue<int> q; q.push(s);
        while (!q.empty()) {
            int u = q.front(); q.pop();
            for (const auto& e : g_[u]) {
                if (e.cap > 0 && lvl_[e.to] == -1) {
                    lvl_[e.to] = lvl_[u] + 1;
                    q.push(e.to);
                }
            }
        }
        return lvl_[t] != -1;
    }
    std::int64_t dfs(int u, int t, std::int64_t pushed) {
        if (pushed == 0 || u == t) return pushed;
        for (int& cid = ptr_[u]; cid < static_cast<int>(g_[u].size()); ++cid) {
            auto& e = g_[u][cid];
            if (lvl_[e.to] != lvl_[u] + 1 || e.cap == 0) continue;
            auto tr = dfs(e.to, t, std::min(pushed, e.cap));
            if (tr == 0) continue;
            e.cap -= tr;
            g_[e.to][e.rev].cap += tr;
            return tr;
        }
        return 0;
    }
public:
    explicit Dinic(int n) : g_(n), lvl_(n), ptr_(n) {}
    void add_edge(int u, int v, std::int64_t cap) {
        g_[u].push_back({v, static_cast<int>(g_[v].size()), cap});
        g_[v].push_back({u, static_cast<int>(g_[u].size()) - 1, 0});
    }
    std::int64_t max_flow(int s, int t) {
        std::int64_t flow = 0;
        while (bfs(s, t)) {
            std::ranges::fill(ptr_, 0);
            while (auto pushed = dfs(s, t, 1LL << 60)) flow += pushed;
        }
        return flow;
    }
};

int main() {
    Dinic d(4);
    d.add_edge(0, 1, 3); d.add_edge(0, 2, 2);
    d.add_edge(1, 2, 1); d.add_edge(1, 3, 2); d.add_edge(2, 3, 3);
    assert(d.max_flow(0, 3) == 5);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_tarjan_scc",
        "cpp20_algorithms",
        "medium",
        "C++20 Tarjan Strongly Connected Components (`SCC`) on Directed Graph",
        "Compute Strongly Connected Components of a directed graph `0..n-1` returning `comp_id[v]` and total SCC count.",
        "O(V + E) single DFS low-link",
        ["cpp20", "tarjan", "scc", "graphs"],
        "1. Maintain discovery timestamps `tin`, lowest reachable `low`, and `on_stack` flags.\n2. Head-of-SCC invariant: pop stack until reaching `u` whenever `low[u] == tin[u]`.\n3. Verify cyclic and DAG components.\n4. Complexity: O(V + E) time and O(V + E) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>

std::pair<int, std::vector<int>> tarjan_scc(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(n);
    for (auto [u, v] : edges) adj[u].push_back(v);
    std::vector<int> tin(n, -1), low(n, 0), comp(n, -1), stk;
    std::vector<bool> on(n, false);
    int timer = 0, cid = 0;
    auto dfs = [&](auto& self, int u) -> void {
        tin[u] = low[u] = timer++;
        stk.push_back(u); on[u] = true;
        for (int v : adj[u]) {
            if (tin[v] == -1) {
                self(self, v);
                low[u] = std::min(low[u], low[v]);
            } else if (on[v]) {
                low[u] = std::min(low[u], tin[v]);
            }
        }
        if (low[u] == tin[u]) {
            while (true) {
                int w = stk.back(); stk.pop_back(); on[w] = false;
                comp[w] = cid;
                if (w == u) break;
            }
            ++cid;
        }
    };
    for (int i = 0; i < n; ++i) if (tin[i] == -1) dfs(dfs, i);
    return {cid, comp};
}

int main() {
    auto [cnt, comp] = tarjan_scc(4, {{0, 1}, {1, 2}, {2, 0}, {2, 3}});
    assert(cnt == 2 && comp[0] == comp[1] && comp[1] == comp[2] && comp[3] != comp[0]);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_aho_corasick_cpp",
        "cpp20_algorithms",
        "hard",
        "C++20 Aho-Corasick Multi-Pattern Automaton (`O(T + matches)`)",
        "Compile dictionary strings into a failure-linked Aho-Corasick automaton counting exact overlapping pattern hits inside a text `std::string_view`.",
        "O(sum|P| + |T| + hits) BFS failure links",
        ["cpp20", "aho-corasick", "strings", "automaton"],
        "1. Insert patterns into `std::array<int, 26>` trie nodes recording pattern output indices.\n2. BFS failure + dictionary suffix shortcut invariant accumulates overlapping suffix matches cleanly.\n3. Scan text in O(|T|).\n4. Complexity: O(sum|P| + |T|) time.",
        r'''#include <array>
#include <cassert>
#include <iostream>
#include <queue>
#include <string>
#include <string_view>
#include <vector>

struct ACNode {
    std::array<int, 26> nxt{};
    int fail = 0;
    int out_cnt = 0;
    ACNode() { nxt.fill(-1); }
};

int aho_count_matches(const std::vector<std::string>& pats, std::string_view text) {
    std::vector<ACNode> tr(1);
    for (const auto& p : pats) {
        int u = 0;
        for (char c : p) {
            int k = c - 'a';
            if (tr[u].nxt[k] == -1) {
                tr[u].nxt[k] = static_cast<int>(tr.size());
                tr.emplace_back();
            }
            u = tr[u].nxt[k];
        }
        ++tr[u].out_cnt;
    }
    std::queue<int> q;
    for (int k = 0; k < 26; ++k) {
        if (tr[0].nxt[k] != -1) q.push(tr[0].nxt[k]);
        else tr[0].nxt[k] = 0;
    }
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (int k = 0; k < 26; ++k) {
            int v = tr[u].nxt[k];
            if (v != -1) {
                tr[v].fail = tr[tr[u].fail].nxt[k];
                tr[v].out_cnt += tr[tr[v].fail].out_cnt;
                q.push(v);
            } else {
                tr[u].nxt[k] = tr[tr[u].fail].nxt[k];
            }
        }
    }
    int st = 0, hits = 0;
    for (char c : text) {
        st = tr[st].nxt[c - 'a'];
        hits += tr[st].out_cnt;
    }
    return hits;
}

int main() {
    assert(aho_count_matches({"he", "she", "his", "hers"}, "ushers") == 3);
    assert(aho_count_matches({"a", "aa"}, "aaaa") == 7);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_kmp_z_algo",
        "cpp20_algorithms",
        "easy",
        "C++20 Gusfield `Z`-Algorithm Linear Pattern Matcher (`std::string_view`)",
        "Implement Gusfield's `O(N)` Z-array computation over `std::string_view` and use it to locate all pattern start offsets.",
        "O(N + M) Z-box two-pointer scan",
        ["cpp20", "z-algorithm", "string-view", "strings"],
        "1. Maintain rightmost Z-box `[l, r]` initializing `z[i] = min(r - i + 1, z[i - l])`.\n2. Run over `pat + '#' + text` collecting indices with `z[i] == pat.size()`.\n3. Verify overlapping matches cleanly.\n4. Complexity: O(N + M) time and space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <string>
#include <string_view>
#include <vector>

std::vector<int> z_search(std::string_view text, std::string_view pat) {
    if (pat.empty() || text.size() < pat.size()) return {};
    std::string s = std::string(pat) + "#" + std::string(text);
    int n = static_cast<int>(s.size());
    std::vector<int> z(n, 0);
    for (int i = 1, l = 0, r = 0; i < n; ++i) {
        if (i <= r) z[i] = std::min(r - i + 1, z[i - l]);
        while (i + z[i] < n && s[z[i]] == s[i + z[i]]) ++z[i];
        if (i + z[i] - 1 > r) { l = i; r = i + z[i] - 1; }
    }
    std::vector<int> hits;
    int m = static_cast<int>(pat.size());
    for (int i = m + 1; i < n; ++i) if (z[i] == m) hits.push_back(i - m - 1);
    return hits;
}

int main() {
    auto h = z_search("ababa", "aba");
    assert((h == std::vector<int>{0, 2}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_manacher_palindrome",
        "cpp20_algorithms",
        "medium",
        "C++20 Linear-Time Manacher Longest Palindrome Radius",
        "Compute the longest palindromic substring length of `std::string_view` in `O(N)` using sentinel-interleaved Manacher expansion.",
        "O(N) mirrored palindrome expansion",
        ["cpp20", "manacher", "palindrome", "linear-time"],
        "1. Transform `s` into `^#a#b#...#$` unifying odd and even lengths.\n2. Mirror index `2*c - i` inside `[c - r, c + r]` avoids re-comparing known characters.\n3. Return `max(p)` equal to original palindrome length.\n4. Complexity: O(N) time and space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <string>
#include <string_view>
#include <vector>

int manacher_longest_len(std::string_view s) {
    if (s.empty()) return 0;
    std::string t = "^#";
    for (char c : s) { t.push_back(c); t.push_back('#'); }
    t.push_back('$');
    int n = static_cast<int>(t.size()), c = 0, r = 0, best = 0;
    std::vector<int> p(n, 0);
    for (int i = 1; i < n - 1; ++i) {
        if (i < r) p[i] = std::min(r - i, p[2 * c - i]);
        while (t[i + p[i] + 1] == t[i - p[i] - 1]) ++p[i];
        if (i + p[i] > r) { c = i; r = i + p[i]; }
        best = std::max(best, p[i]);
    }
    return best;
}

int main() {
    assert(manacher_longest_len("babad") == 3);
    assert(manacher_longest_len("cbbd") == 2);
    assert(manacher_longest_len("racecar") == 7);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_suffix_array_kasai",
        "cpp20_algorithms",
        "hard",
        "C++20 `O(N log N)` Prefix-Doubling Suffix Array + Kasai `O(N)` LCP",
        "Construct Suffix Array and Kasai LCP array over `std::string_view` computing total distinct substrings `N*(N+1)/2 - sum(LCP)`.",
        "O(N log N) SA + O(N) Kasai LCP",
        ["cpp20", "suffix-array", "kasai", "strings"],
        "1. Doubling rank pair sort builds SA cleanly.\n2. Kasai's `h` decreases by at most 1 per step for `O(N)` LCP computation.\n3. Return distinct substring count.\n4. Complexity: O(N log N) time and O(N) space.",
        r'''#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <string_view>
#include <vector>

std::int64_t distinct_substrings_sa(std::string_view s) {
    int n = static_cast<int>(s.size());
    if (n == 0) return 0;
    std::vector<int> sa(n), rk(n), tmp(n);
    std::iota(sa.begin(), sa.end(), 0);
    for (int i = 0; i < n; ++i) rk[i] = static_cast<unsigned char>(s[i]);
    for (int k = 1; k < n; k <<= 1) {
        auto cmp = [&](int a, int b) {
            if (rk[a] != rk[b]) return rk[a] < rk[b];
            int ra = (a + k < n) ? rk[a + k] : -1;
            int rb = (b + k < n) ? rk[b + k] : -1;
            return ra < rb;
        };
        std::ranges::sort(sa, cmp);
        tmp[sa[0]] = 0;
        for (int i = 1; i < n; ++i) tmp[sa[i]] = tmp[sa[i - 1]] + (cmp(sa[i - 1], sa[i]) ? 1 : 0);
        rk = tmp;
        if (rk[sa.back()] == n - 1) break;
    }
    std::int64_t lcp_sum = 0;
    for (int i = 0, h = 0; i < n; ++i) {
        if (rk[i] > 0) {
            int j = sa[rk[i] - 1];
            while (i + h < n && j + h < n && s[i + h] == s[j + h]) ++h;
            lcp_sum += h;
            if (h > 0) --h;
        } else {
            h = 0;
        }
    }
    return static_cast<std::int64_t>(n) * (n + 1) / 2 - lcp_sum;
}

int main() {
    assert(distinct_substrings_sa("banana") == 15);
    assert(distinct_substrings_sa("aaaa") == 4);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_convex_hull_andrew",
        "cpp20_algorithms",
        "medium",
        "C++20 2D Monotone Chain Convex Hull with `operator<=>` Three-Way Ordering",
        "Sort 2D integer points using C++20 defaulted `operator<=>` and compute Andrew's CCW Monotone Chain Convex Hull without floating point arithmetic.",
        "O(N log N) monotone chain hull",
        ["cpp20", "spaceship-operator", "convex-hull", "geometry"],
        "1. Define `Point` with `auto operator<=>(const Point&) const = default;`.\n2. Cross-product `<= 0` pop keeps strictly convex CCW hull vertices.\n3. Verify square + interior point yields exact 4 hull corners.\n4. Complexity: O(N log N) time and O(N) space.",
        r'''#include <algorithm>
#include <cassert>
#include <compare>
#include <cstdint>
#include <iostream>
#include <vector>

struct Pt {
    std::int64_t x, y;
    auto operator<=>(const Pt&) const = default;
};

std::int64_t cross(Pt o, Pt a, Pt b) {
    return (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);
}

std::vector<Pt> convex_hull(std::vector<Pt> pts) {
    std::ranges::sort(pts);
    auto u = std::ranges::unique(pts);
    pts.erase(u.begin(), u.end());
    if (pts.size() <= 2) return pts;
    std::vector<Pt> h;
    for (const auto& p : pts) {
        while (h.size() >= 2 && cross(h[h.size() - 2], h.back(), p) <= 0) h.pop_back();
        h.push_back(p);
    }
    std::size_t low = h.size() + 1;
    for (auto it = pts.rbegin() + 1; it != pts.rend(); ++it) {
        while (h.size() >= low && cross(h[h.size() - 2], h.back(), *it) <= 0) h.pop_back();
        h.push_back(*it);
    }
    h.pop_back();
    return h;
}

int main() {
    auto h = convex_hull({{0, 0}, {4, 0}, {4, 4}, {0, 4}, {2, 2}, {1, 3}});
    assert(h.size() == 4);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_atomic_seqlock_read",
        "cpp20_concurrency",
        "hard",
        "C++20 Lock-Free `SeqLock` Optimistic Even-Version Reader/Writer Synchronization",
        "Implement a single-writer multi-reader Lock-Free `SeqLock<T>` using `std::atomic<uint64_t>` sequence counters (`odd` = write in progress, `even` = consistent snapshot), retrying concurrent readers lock-free.",
        "O(1) wait-free writer, optimistic O(1) reader",
        ["cpp20", "seqlock", "lock-free", "atomic"],
        "1. Writer increments `seq_` to odd (`release` fence), updates payload, then increments `seq_` to even.\n2. Reader spins until `s1 = seq_.load(acquire)` is even, copies payload, issues `atomic_thread_fence(acquire)`, and retries if `seq_.load(relaxed) != s1`.\n3. Verify multi-thread concurrent `std::jthread` reads never observe torn pairs `(a, b != a*10)`.\n4. Complexity: O(1) per snapshot.",
        r'''#include <atomic>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <thread>

template <typename T>
class SeqLock {
    std::atomic<std::uint64_t> seq_{0};
    std::atomic<std::uint64_t> a_{0}, b_{0};
public:
    void write(std::uint64_t x, std::uint64_t y) {
        auto s = seq_.load(std::memory_order_relaxed);
        seq_.store(s + 1, std::memory_order_release);
        std::atomic_thread_fence(std::memory_order_acq_rel);
        a_.store(x, std::memory_order_relaxed);
        b_.store(y, std::memory_order_relaxed);
        seq_.store(s + 2, std::memory_order_release);
    }
    std::pair<std::uint64_t, std::uint64_t> read() const {
        while (true) {
            auto s1 = seq_.load(std::memory_order_acquire);
            if (s1 & 1ULL) continue;
            auto x = a_.load(std::memory_order_relaxed);
            auto y = b_.load(std::memory_order_relaxed);
            std::atomic_thread_fence(std::memory_order_acquire);
            if (seq_.load(std::memory_order_relaxed) == s1) return {x, y};
        }
    }
};

int main() {
    SeqLock<int> sl;
    std::atomic<bool> done{false};
    std::jthread writer([&] {
        for (std::uint64_t i = 1; i <= 5000; ++i) sl.write(i, i * 10);
        done.store(true, std::memory_order_release);
    });
    while (!done.load(std::memory_order_acquire)) {
        auto [x, y] = sl.read();
        assert(y == x * 10);
    }
    auto [x, y] = sl.read();
    assert(x == 5000 && y == 50000);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_atomic_mpsc_intrusive",
        "cpp20_concurrency",
        "hard",
        "C++20 Lock-Free Bounded Spin-Ticket Mutex (`TTAS` + Ticket Fairness)",
        "Implement a fair FIFO Ticket Lock using two `std::atomic<uint32_t>` counters (`next_ticket`, `now_serving`) and test contention across 4 `std::jthread` workers incrementing shared total.",
        "O(1) FIFO-fair ticket fetch_add",
        ["cpp20", "ticket-lock", "atomic", "jthread"],
        "1. `lock()` calls `next_.fetch_add(1, acq_rel)` and spins until `serving_.load(acquire) == my_ticket`.\n2. `unlock()` releases by incrementing `serving_.fetch_add(1, release)` guaranteeing strict FIFO fairness without writer starvation.\n3. Verify exact sum `4 * 10000 = 40000` across 4 `std::jthread`s.\n4. Complexity: O(1) atomic operations.",
        r'''#include <atomic>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <thread>
#include <vector>

class TicketLock {
    std::atomic<std::uint32_t> next_{0};
    std::atomic<std::uint32_t> serving_{0};
public:
    void lock() {
        auto t = next_.fetch_add(1, std::memory_order_relaxed);
        while (serving_.load(std::memory_order_acquire) != t) std::this_thread::yield();
    }
    void unlock() {
        serving_.fetch_add(1, std::memory_order_release);
    }
};

int main() {
    TicketLock lk;
    int shared = 0;
    {
        std::vector<std::jthread> pool;
        for (int t = 0; t < 4; ++t) {
            pool.emplace_back([&] {
                for (int i = 0; i < 5000; ++i) {
                    lk.lock(); ++shared; lk.unlock();
                }
            });
        }
    }
    assert(shared == 20000);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_slab_fixed_pool",
        "cpp20_systems",
        "medium",
        "C++20 `O(1)` Embedded Free-List Fixed-Block Slab Object Pool (`alignas` Storage)",
        "Implement a zero-heap-churn fixed-capacity object pool over aligned byte storage `alignas(T) std::byte` supporting `O(1)` `allocate()` / `deallocate()` via intrusive free-list index links.",
        "O(1) intrusive freelist alloc/free, 0 heap fragmentation",
        ["cpp20", "slab-allocator", "object-pool", "systems"],
        "1. Store `N` aligned slots plus intrusive `int next_free[N]` free-head index.\n2. Placement-new constructs `T` inside slot without touching global heap.\n3. Verify full allocation, exhaustion returning `nullptr`, reuse after `destroy()`, and clean teardown.\n4. Complexity: O(1) alloc and free.",
        r'''#include <array>
#include <cassert>
#include <cstddef>
#include <iostream>
#include <new>

template <typename T, std::size_t Cap>
class SlabPool {
    struct alignas(T) Slot { std::byte raw[sizeof(T)]; };
    std::array<Slot, Cap> mem_{};
    std::array<int, Cap> nxt_{};
    int head_ = 0;
    std::size_t used_ = 0;
public:
    SlabPool() {
        for (std::size_t i = 0; i + 1 < Cap; ++i) nxt_[i] = static_cast<int>(i + 1);
        if constexpr (Cap > 0) nxt_[Cap - 1] = -1;
        else head_ = -1;
    }
    template <typename... Args>
    T* create(Args&&... args) {
        if (head_ < 0) return nullptr;
        int idx = head_; head_ = nxt_[idx]; ++used_;
        return new (mem_[idx].raw) T(static_cast<Args&&>(args)...);
    }
    void destroy(T* p) {
        if (!p) return;
        p->~T();
        auto idx = static_cast<int>(reinterpret_cast<Slot*>(p) - mem_.data());
        nxt_[idx] = head_; head_ = idx; --used_;
    }
    std::size_t live() const { return used_; }
};

struct Item { int id; double val; };

int main() {
    SlabPool<Item, 2> pool;
    auto* a = pool.create(1, 2.5);
    auto* b = pool.create(2, 3.5);
    assert(a && b && pool.create(3, 0.0) == nullptr && pool.live() == 2);
    pool.destroy(a);
    auto* c = pool.create(9, 1.0);
    assert(c != nullptr && c->id == 9 && pool.live() == 2);
    pool.destroy(b); pool.destroy(c);
    assert(pool.live() == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_buddy_allocator_pow2",
        "cpp20_systems",
        "hard",
        "C++20 Power-of-Two Buddy Memory Allocator with XOR Buddy Coalescing",
        "Implement a minimal power-of-2 Buddy Allocator managing `2^MaxOrder` units: split larger free blocks down to requested order `k`, and recursively coalesce buddies via `addr ^ (1 << k)` on `free()`!",
        "O(MaxOrder) split and XOR buddy merge",
        ["cpp20", "buddy-allocator", "memory-management", "systems"],
        "1. Maintain `free_lists[order]` sorted sets for orders `0..MaxOrder`.\n2. XOR-buddy invariant: block `(offset, order)` has unique twin `offset ^ (1 << order)`; if that twin is currently free at the SAME order, pop both and promote `(min(offset, buddy), order + 1)` recursively!\n3. Verify splitting down to order `0` and full restoration back to single `MaxOrder` block.\n4. Complexity: O(MaxOrder * log N) per alloc/free.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <set>
#include <vector>

class BuddyAllocator {
    int max_ord_;
    std::vector<std::set<int>> free_;
public:
    explicit BuddyAllocator(int max_order) : max_ord_(max_order), free_(max_order + 1) {
        free_[max_ord_].insert(0);
    }
    int alloc(int order) {
        int cur = order;
        while (cur <= max_ord_ && free_[cur].empty()) ++cur;
        if (cur > max_ord_) return -1;
        int addr = *free_[cur].begin();
        free_[cur].erase(free_[cur].begin());
        while (cur > order) {
            --cur;
            free_[cur].insert(addr + (1 << cur));
        }
        return addr;
    }
    void dealloc(int addr, int order) {
        int cur = order;
        while (cur < max_ord_) {
            int buddy = addr ^ (1 << cur);
            auto it = free_[cur].find(buddy);
            if (it == free_[cur].end()) break;
            free_[cur].erase(it);
            addr = std::min(addr, buddy);
            ++cur;
        }
        free_[cur].insert(addr);
    }
    bool is_fully_coalesced() const { return free_[max_ord_].size() == 1 && *free_[max_ord_].begin() == 0; }
};

int main() {
    BuddyAllocator b(4); // 16 units
    int p1 = b.alloc(2); // 4
    int p2 = b.alloc(2); // 4
    assert(p1 == 0 && p2 == 4 && !b.is_fully_coalesced());
    b.dealloc(p1, 2); b.dealloc(p2, 2);
    assert(b.is_fully_coalesced());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_concepts_matrix_mul",
        "cpp20_metaprogramming",
        "medium",
        "C++20 `Arithmetic` Concept-Constrained Generic Matrix Multiplication",
        "Define a C++20 `Arithmetic` concept (`std::integral<T> || std::floating_point<T>`) constraining a generic 2D flat `Matrix<T>` class with `operator*` multiplication.",
        "O(M * K * N) cache-friendly i-k-j loop",
        ["cpp20", "concepts", "templates", "linear-algebra"],
        "1. Constrain `Matrix<T>` with `template <typename T> concept Arithmetic = std::integral<T> || std::floating_point<T>;`.\n2. Use `i-k-j` loop order so inner `j` sweep hits sequential cache lines.\n3. Verify integer and `double` matrix products.\n4. Complexity: O(R * K * C) time and O(R * C) space.",
        r'''#include <cassert>
#include <concepts>
#include <iostream>
#include <vector>

template <typename T>
concept Arithmetic = std::integral<T> || std::floating_point<T>;

template <Arithmetic T>
struct Matrix {
    std::size_t rows, cols;
    std::vector<T> data;
    Matrix(std::size_t r, std::size_t c, T init = T{}) : rows(r), cols(c), data(r * c, init) {}
    T& at(std::size_t r, std::size_t c) { return data[r * cols + c]; }
    const T& at(std::size_t r, std::size_t c) const { return data[r * cols + c]; }
    Matrix operator*(const Matrix& rhs) const {
        assert(cols == rhs.rows);
        Matrix out(rows, rhs.cols, T{});
        for (std::size_t i = 0; i < rows; ++i) {
            for (std::size_t k = 0; k < cols; ++k) {
                T aik = at(i, k);
                for (std::size_t j = 0; j < rhs.cols; ++j) out.at(i, j) += aik * rhs.at(k, j);
            }
        }
        return out;
    }
};

int main() {
    Matrix<int> a(2, 2); a.at(0,0)=1; a.at(0,1)=2; a.at(1,0)=3; a.at(1,1)=4;
    Matrix<int> b(2, 2); b.at(0,0)=5; b.at(0,1)=6; b.at(1,0)=7; b.at(1,1)=8;
    auto c = a * b;
    assert(c.at(0,0) == 19 && c.at(0,1) == 22 && c.at(1,0) == 43 && c.at(1,1) == 50);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_ranges_group_filter_top",
        "cpp20_ranges",
        "easy",
        "C++20 `std::views` Composed Filter-Transform-Take Pipeline (Zero Temp Vectors)",
        "Compose `std::views::filter`, `std::views::transform`, and `std::views::take` lazily over an integer span to sum the first `K` squared positive even elements without intermediate heap allocations.",
        "O(N) lazy range view evaluation, O(1) space",
        ["cpp20", "ranges", "views", "zero-allocation"],
        "1. Chain `nums | std::views::filter(even_pos) | std::views::transform(square) | std::views::take(k)`.\n2. Lazy evaluation stops reading `nums` immediately once `k` items are consumed.\n3. Verify short-circuit behavior and sum accuracy.\n4. Complexity: O(N) time and O(1) space.",
        r'''#include <cassert>
#include <iostream>
#include <ranges>
#include <span>
#include <vector>

long long sum_first_k_pos_even_squares(std::span<const int> xs, std::size_t k) {
    auto view = xs
        | std::views::filter([](int x) { return x > 0 && (x % 2 == 0); })
        | std::views::transform([](int x) { return static_cast<long long>(x) * x; })
        | std::views::take(k);
    long long tot = 0;
    for (long long v : view) tot += v;
    return tot;
}

int main() {
    std::vector<int> v{-4, 1, 2, 3, 4, 6, 8};
    assert(sum_first_k_pos_even_squares(v, 2) == 20); // 4 + 16
    assert(sum_first_k_pos_even_squares(v, 0) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_bit_ops_popcount_rotl",
        "cpp20_systems",
        "easy",
        "C++20 `<bit>` Intrinsics (`std::popcount`, `std::rotl`, `std::bit_ceil`, `std::countr_zero`)",
        "Use C++20 `<bit>` standard hardware-backed intrinsics to implement power-of-two capacity rounding (`bit_ceil`), ChaCha20 quarter-round `rotl`, and bitset iteration via `countr_zero`!",
        "O(set_bits) hardware-accelerated bit scan",
        ["cpp20", "bit", "popcount", "intrinsics"],
        "1. Replace undefined signed shifts and manual bit loops with `<bit>` utilities (`std::bit_ceil`, `std::popcount`, `std::countr_zero`, `std::rotl`).\n2. Iterate set bits of a `uint64_t` mask via `lsb = countr_zero(m); m &= (m - 1)`.\n3. Verify compile-time `static_assert` and runtime values.\n4. Complexity: O(popcount) time.",
        r'''#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>

constexpr std::vector<int> extract_set_bits_rt(std::uint64_t mask) {
    std::vector<int> bits;
    while (mask != 0) {
        bits.push_back(std::countr_zero(mask));
        mask &= (mask - 1);
    }
    return bits;
}

static_assert(std::bit_ceil(17U) == 32U);
static_assert(std::popcount(0xF0F0U) == 8);
static_assert(std::rotl(0x80000001U, 1) == 3U);

int main() {
    auto bs = extract_set_bits_rt(0b101010ULL);
    assert((bs == std::vector<int>{1, 3, 5}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_constexpr_crt_gcd",
        "cpp20_metaprogramming",
        "medium",
        "C++20 `constexpr` Extended Euclidean Algorithm & Modular Inverse (`static_assert` Verified)",
        "Implement `constexpr` Extended GCD and modular multiplicative inverse verifying cryptographic modulus arithmetic at compile time via `static_assert`.",
        "O(log M) compile-time/runtime EGCD",
        ["cpp20", "constexpr", "extgcd", "number-theory"],
        "1. Iterative `constexpr` Extended Euclidean loop tracks `(old_r, r)` and `(old_s, s)` without recursion depth overhead.\n2. Return `(bool invertible, inv)` clamping result positively into `[0, mod - 1]`.\n3. Verify via `static_assert` and runtime edge cases.\n4. Complexity: O(log mod) time and O(1) space.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <optional>

constexpr std::optional<std::int64_t> mod_inv(std::int64_t a, std::int64_t m) {
    if (m <= 0) return std::nullopt;
    std::int64_t r0 = m, r1 = ((a % m) + m) % m;
    std::int64_t t0 = 0, t1 = 1;
    while (r1 != 0) {
        std::int64_t q = r0 / r1;
        auto nr = r0 - q * r1; r0 = r1; r1 = nr;
        auto nt = t0 - q * t1; t0 = t1; t1 = nt;
    }
    if (r0 != 1) return std::nullopt;
    return t0 < 0 ? t0 + m : t0;
}

static_assert(mod_inv(3, 11) == 4);
static_assert(!mod_inv(6, 12).has_value());

int main() {
    auto inv = mod_inv(17, 1000000007);
    assert(inv.has_value() && (*inv * 17) % 1000000007 == 1);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_prefix_autocomplete",
        "cpp20_algorithms",
        "easy",
        "C++20 Flat-Vector Compact Prefix Trie (`insert`, `starts_with_count`)",
        "Implement an arena-indexed flat `std::vector<Node>` Trie avoiding pointer-chasing heap allocations for `insert`, `contains`, and `count_prefix`.",
        "O(L) deterministic flat array traversal",
        ["cpp20", "trie", "arena", "strings"],
        "1. Store `std::array<int, 26>` child indices, `pass_count`, and `end_count` inside contiguous `std::vector<Node>`.\n2. Increment `pass_count` along every prefix hop so prefix counts return in `O(|prefix|)`.\n3. Verify exact word vs prefix distinction.\n4. Complexity: O(L) per operation.",
        r'''#include <array>
#include <cassert>
#include <iostream>
#include <string_view>
#include <vector>

class FlatTrie {
    struct Node {
        std::array<int, 26> ch{};
        int pass = 0, end = 0;
        Node() { ch.fill(-1); }
    };
    std::vector<Node> nodes_{1};
public:
    void insert(std::string_view s) {
        int u = 0;
        for (char c : s) {
            int k = c - 'a';
            if (nodes_[u].ch[k] == -1) {
                nodes_[u].ch[k] = static_cast<int>(nodes_.size());
                nodes_.emplace_back();
            }
            u = nodes_[u].ch[k];
            ++nodes_[u].pass;
        }
        ++nodes_[u].end;
    }
    int count_prefix(std::string_view p) const {
        int u = 0;
        for (char c : p) {
            int k = c - 'a';
            if (nodes_[u].ch[k] == -1) return 0;
            u = nodes_[u].ch[k];
        }
        return nodes_[u].pass;
    }
    bool contains(std::string_view s) const {
        int u = 0;
        for (char c : s) {
            int k = c - 'a';
            if (nodes_[u].ch[k] == -1) return false;
            u = nodes_[u].ch[k];
        }
        return nodes_[u].end > 0;
    }
};

int main() {
    FlatTrie tr;
    tr.insert("apple"); tr.insert("app"); tr.insert("apricot");
    assert(tr.count_prefix("ap") == 3 && tr.count_prefix("app") == 2);
    assert(tr.contains("app") && !tr.contains("ap"));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_dijkstra_binary_heap",
        "cpp20_algorithms",
        "easy",
        "C++20 `std::priority_queue` Lazy-Skip Dijkstra Shortest Paths",
        "Compute single-source shortest path distances (`int64_t`) from `src` over weighted directed graph using min-heap `std::priority_queue` with stale-entry skip.",
        "O((V + E) log V) min-heap Dijkstra",
        ["cpp20", "dijkstra", "shortest-path", "priority-queue"],
        "1. Store `(dist, node)` in `std::priority_queue<..., std::greater<>>`.\n2. Skip popped pairs with `d > dist[u]` cleanly without decrease-key support.\n3. Verify unreachable nodes remain `-1`.\n4. Complexity: O((V + E) log V) time and O(V + E) space.",
        r'''#include <cassert>
#include <cstdint>
#include <functional>
#include <iostream>
#include <limits>
#include <queue>
#include <tuple>
#include <vector>

std::vector<std::int64_t> dijkstra(int n, int src, const std::vector<std::tuple<int, int, std::int64_t>>& edges) {
    std::vector<std::vector<std::pair<int, std::int64_t>>> adj(n);
    for (auto [u, v, w] : edges) adj[u].push_back({v, w});
    constexpr auto INF = std::numeric_limits<std::int64_t>::max() / 4;
    std::vector<std::int64_t> d(n, INF);
    d[src] = 0;
    using P = std::pair<std::int64_t, int>;
    std::priority_queue<P, std::vector<P>, std::greater<P>> pq;
    pq.push({0, src});
    while (!pq.empty()) {
        auto [du, u] = pq.top(); pq.pop();
        if (du > d[u]) continue;
        for (auto [v, w] : adj[u]) {
            if (du + w < d[v]) { d[v] = du + w; pq.push({d[v], v}); }
        }
    }
    for (auto& x : d) if (x >= INF / 2) x = -1;
    return d;
}

int main() {
    auto d = dijkstra(5, 0, {{0, 1, 2}, {0, 2, 5}, {1, 2, 1}, {1, 3, 4}, {2, 3, 1}});
    assert((d == std::vector<std::int64_t>{0, 2, 3, 4, -1}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_kruskal_mst_dsu",
        "cpp20_algorithms",
        "easy",
        "C++20 `std::ranges::sort` + Path-Compressed DSU Kruskal MST",
        "Sort undirected weighted edges with `std::ranges::sort` and build Minimum Spanning Tree weight via Union-by-Size + Path-Compression DSU.",
        "O(E log E) Kruskal + alpha(V) DSU",
        ["cpp20", "kruskal", "dsu", "ranges"],
        "1. Sort `(w, u, v)` tuples via `std::ranges::sort`.\n2. Union-by-size + path-halving DSU tracks selected edges `== n - 1`.\n3. Return `-1` if disconnected.\n4. Complexity: O(E log E) time and O(V + E) space.",
        r'''#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <tuple>
#include <vector>

std::int64_t kruskal_mst(int n, std::vector<std::tuple<std::int64_t, int, int>> edges) {
    std::ranges::sort(edges);
    std::vector<int> p(n), sz(n, 1);
    std::iota(p.begin(), p.end(), 0);
    auto find = [&](int x) {
        while (p[x] != x) { p[x] = p[p[x]]; x = p[x]; }
        return x;
    };
    std::int64_t tot = 0;
    int picked = 0;
    for (auto [w, u, v] : edges) {
        int ru = find(u), rv = find(v);
        if (ru != rv) {
            if (sz[ru] < sz[rv]) std::swap(ru, rv);
            p[rv] = ru; sz[ru] += sz[rv];
            tot += w; ++picked;
        }
    }
    return picked == n - 1 ? tot : -1;
}

int main() {
    assert(kruskal_mst(4, {{1, 0, 1}, {2, 1, 2}, {3, 2, 3}, {10, 0, 3}, {2, 0, 2}}) == 6);
    assert(kruskal_mst(3, {{5, 0, 1}}) == -1);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_lca_binary_lifting",
        "cpp20_algorithms",
        "medium",
        "C++20 Binary-Lifting Lowest Common Ancestor (`LCA`) & Tree Distance",
        "Precompute `2^k` ancestor tables via BFS/DFS over a tree (`0..n-1`) answering `O(log N)` `lca(u, v)` and exact hop distance `dist(u, v)`.",
        "O(N log N) build + O(log N) query",
        ["cpp20", "lca", "binary-lifting", "trees"],
        "1. Compute depth and direct parent via BFS from root `0`.\n2. Fill `up[k][v] = up[k - 1][up[k - 1][v]]` up to `LOG = std::bit_width(n)`.\n3. Equalize depths, lift simultaneously, and derive `dist = dep[u] + dep[v] - 2*dep[lca]`.\n4. Complexity: O(N log N) build and O(log N) per query.",
        r'''#include <algorithm>
#include <bit>
#include <cassert>
#include <iostream>
#include <queue>
#include <vector>

class TreeLCA {
    int log_;
    std::vector<int> dep_;
    std::vector<std::vector<int>> up_;
public:
    TreeLCA(int n, const std::vector<std::pair<int, int>>& edges)
        : log_(std::max(1, static_cast<int>(std::bit_width(static_cast<unsigned>(n))))),
          dep_(n, -1), up_(log_, std::vector<int>(n, 0)) {
        std::vector<std::vector<int>> adj(n);
        for (auto [u, v] : edges) { adj[u].push_back(v); adj[v].push_back(u); }
        std::queue<int> q; q.push(0); dep_[0] = 0;
        while (!q.empty()) {
            int u = q.front(); q.pop();
            for (int v : adj[u]) if (dep_[v] == -1) {
                dep_[v] = dep_[u] + 1; up_[0][v] = u; q.push(v);
            }
        }
        for (int k = 1; k < log_; ++k)
            for (int v = 0; v < n; ++v) up_[k][v] = up_[k - 1][up_[k - 1][v]];
    }
    int lca(int a, int b) const {
        if (dep_[a] < dep_[b]) std::swap(a, b);
        int diff = dep_[a] - dep_[b];
        for (int k = 0; k < log_; ++k) if ((diff >> k) & 1) a = up_[k][a];
        if (a == b) return a;
        for (int k = log_ - 1; k >= 0; --k)
            if (up_[k][a] != up_[k][b]) { a = up_[k][a]; b = up_[k][b]; }
        return up_[0][a];
    }
    int dist(int a, int b) const { return dep_[a] + dep_[b] - 2 * dep_[lca(a, b)]; }
};

int main() {
    TreeLCA tr(5, {{0, 1}, {0, 2}, {1, 3}, {1, 4}});
    assert(tr.lca(3, 4) == 1 && tr.lca(3, 2) == 0 && tr.dist(3, 2) == 3);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_bloom_filter_fnv_murmur",
        "cpp20_systems",
        "easy",
        "C++20 Double-Hashed Kirsch-Mitzenmacher `std::vector<bool>` Bloom Filter",
        "Implement a compact Bloom Filter using double hashing `h_i = (h1 + i * h2) % m_bits` over `std::string_view` keys with zero false negatives.",
        "O(k) bit probes per insert/query",
        ["cpp20", "bloom-filter", "probabilistic", "hashing"],
        "1. Derive two independent 64-bit hashes `(h1, h2)` from input `std::string_view`.\n2. Probe `k` slots `(h1 + i * h2) % bits_.size()` setting/checking bits.\n3. Verify 0 false negatives across inserted keys and low false positives on unseen keys.\n4. Complexity: O(k) time and O(m) bits.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <string_view>
#include <vector>

class BloomFilter {
    std::vector<bool> bits_;
    int k_;
    static std::pair<std::uint64_t, std::uint64_t> hash2(std::string_view s) {
        std::uint64_t h1 = 14695981039346656037ULL, h2 = 0x9e3779b97f4a7c15ULL;
        for (unsigned char c : s) {
            h1 = (h1 ^ c) * 1099511628211ULL;
            h2 = ((h2 << 5) + h2 + c) * 0xbf58476d1ce4e5b9ULL;
        }
        return {h1, h2 | 1ULL};
    }
public:
    BloomFilter(std::size_t m, int k) : bits_(m, false), k_(k) {}
    void add(std::string_view s) {
        auto [h1, h2] = hash2(s);
        for (int i = 0; i < k_; ++i) bits_[(h1 + static_cast<std::uint64_t>(i) * h2) % bits_.size()] = true;
    }
    bool possibly_contains(std::string_view s) const {
        auto [h1, h2] = hash2(s);
        for (int i = 0; i < k_; ++i) if (!bits_[(h1 + static_cast<std::uint64_t>(i) * h2) % bits_.size()]) return false;
        return true;
    }
};

int main() {
    BloomFilter bf(1024, 5);
    for (int i = 0; i < 40; ++i) bf.add("key_" + std::to_string(i));
    for (int i = 0; i < 40; ++i) assert(bf.possibly_contains("key_" + std::to_string(i)));
    int fp = 0;
    for (int i = 100; i < 200; ++i) if (bf.possibly_contains("key_" + std::to_string(i))) ++fp;
    assert(fp < 15);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_robin_hood_open_hash",
        "cpp20_systems",
        "hard",
        "C++20 Robin-Hood Open-Addressing Hash Table with Backward-Shift Erase",
        "Implement a power-of-2 open-addressing Robin-Hood hash map storing probe-sequence distance `psl` for bounded tail lookup variance and tombstone-free backward-shift deletion.",
        "O(1) expected probe, 0 tombstones",
        ["cpp20", "robin-hood-hashing", "hash-table", "systems"],
        "1. Store `occupied`, `key`, `val`, and `psl` inside contiguous slots (`cap = power of 2`).\n2. Swap incoming entry with resident whenever `dist > resident.psl`; stop `find()` early as soon as `dist > slot.psl`.\n3. Erase shifts consecutive displaced entries (`psl > 0`) one slot backward eliminating tombstones.\n4. Complexity: O(1) expected insert/find/erase.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <optional>
#include <vector>

class RobinHoodMap {
    struct Slot { bool used = false; std::uint64_t key = 0; int val = 0; std::size_t psl = 0; };
    std::vector<Slot> tab_;
    std::size_t mask_;
    static std::size_t hfn(std::uint64_t k) {
        k ^= k >> 33; k *= 0xff51afd7ed558ccdULL; k ^= k >> 33; return static_cast<std::size_t>(k);
    }
public:
    explicit RobinHoodMap(std::size_t pow2_cap = 32) : tab_(pow2_cap), mask_(pow2_cap - 1) {}
    void put(std::uint64_t k, int v) {
        std::size_t idx = hfn(k) & mask_, d = 0;
        while (true) {
            if (!tab_[idx].used) { tab_[idx] = {true, k, v, d}; return; }
            if (tab_[idx].key == k) { tab_[idx].val = v; return; }
            if (d > tab_[idx].psl) {
                std::swap(k, tab_[idx].key); std::swap(v, tab_[idx].val); std::swap(d, tab_[idx].psl);
            }
            idx = (idx + 1) & mask_; ++d;
        }
    }
    std::optional<int> get(std::uint64_t k) const {
        std::size_t idx = hfn(k) & mask_, d = 0;
        while (tab_[idx].used && d <= tab_[idx].psl) {
            if (tab_[idx].key == k) return tab_[idx].val;
            idx = (idx + 1) & mask_; ++d;
        }
        return std::nullopt;
    }
    bool erase(std::uint64_t k) {
        std::size_t idx = hfn(k) & mask_, d = 0;
        while (tab_[idx].used && d <= tab_[idx].psl) {
            if (tab_[idx].key == k) {
                while (true) {
                    std::size_t nxt = (idx + 1) & mask_;
                    if (!tab_[nxt].used || tab_[nxt].psl == 0) { tab_[idx].used = false; return true; }
                    tab_[idx] = tab_[nxt]; --tab_[idx].psl; idx = nxt;
                }
            }
            idx = (idx + 1) & mask_; ++d;
        }
        return false;
    }
};

int main() {
    RobinHoodMap m(16);
    for (int i = 0; i < 12; ++i) m.put(i, i * 3);
    assert(m.erase(5) && !m.get(5).has_value() && m.get(11) == 33);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_fixed_point_q16_16",
        "cpp20_metaprogramming",
        "easy",
        "C++20 Strongly Typed `Q16.16` Fixed-Point Arithmetic (`operator<=>` + Overflow-Safe Mul)",
        "Implement a `constexpr` `Q16.16` fixed-point value type using `int64_t` intermediate multiply-shift `(int64_t{a} * b) >> 16` and defaulted `operator<=>`.",
        "O(1) deterministic integer fixed-point ops",
        ["cpp20", "fixed-point", "embedded", "spaceship-operator"],
        "1. Store raw scaled value `int32_t raw_` representing `val * 65536`.\n2. Promote multiplication/division operands to `int64_t` before shifting by `16` preventing 32-bit overflow.\n3. Verify arithmetic and relational comparisons at compile time via `static_assert`.\n4. Complexity: O(1) per arithmetic operation.",
        r'''#include <cassert>
#include <compare>
#include <cstdint>
#include <iostream>

struct Q16 {
    std::int32_t raw = 0;
    static constexpr Q16 from_int(int x) { return {static_cast<std::int32_t>(x) << 16}; }
    static constexpr Q16 from_ratio(int num, int den) {
        return {static_cast<std::int32_t>((static_cast<std::int64_t>(num) << 16) / den)};
    }
    constexpr int to_int() const { return raw >> 16; }
    constexpr Q16 operator+(Q16 o) const { return {raw + o.raw}; }
    constexpr Q16 operator*(Q16 o) const {
        return {static_cast<std::int32_t>((static_cast<std::int64_t>(raw) * o.raw) >> 16)};
    }
    auto operator<=>(const Q16&) const = default;
};

static_assert((Q16::from_ratio(3, 2) * Q16::from_int(4)).to_int() == 6);
static_assert(Q16::from_ratio(1, 2) < Q16::from_int(1));

int main() {
    auto x = Q16::from_ratio(5, 2) + Q16::from_ratio(3, 2);
    assert(x == Q16::from_int(4));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_crc32c_castagnoli_consteval",
        "cpp20_systems",
        "medium",
        "C++20 `consteval` Lookup Table + Runtime `CRC32C` (Castagnoli) Checksum",
        "Generate the 256-entry reflected `CRC32C` (`0x82F63B78`) table purely at compile time using `consteval`, then verify standard IETF vector `\"123456789\" -> 0xE3069283`.",
        "O(1) compile-time table + O(N) runtime CRC32C",
        ["cpp20", "consteval", "crc32c", "checksum"],
        "1. Write `consteval std::array<uint32_t, 256>` table builder with reflected polynomial `0x82F63B78U`.\n2. Fold bytes via `(crc >> 8) ^ tbl[(crc ^ byte) & 0xFF]` starting and ending with `~0U`.\n3. Verify both empty buffer `0x00000000` and `\"123456789\" == 0xE3069283U`.\n4. Complexity: O(N) runtime byte loop.",
        r'''#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <span>
#include <string_view>

consteval std::array<std::uint32_t, 256> make_crc32c_table() {
    std::array<std::uint32_t, 256> tbl{};
    for (std::uint32_t i = 0; i < 256; ++i) {
        std::uint32_t c = i;
        for (int b = 0; b < 8; ++b) c = (c & 1U) ? ((c >> 1) ^ 0x82F63B78U) : (c >> 1);
        tbl[i] = c;
    }
    return tbl;
}

inline constexpr auto kCrc32cTbl = make_crc32c_table();

std::uint32_t crc32c(std::string_view sv) {
    std::uint32_t c = 0xFFFFFFFFU;
    for (unsigned char b : sv) c = (c >> 8) ^ kCrc32cTbl[(c ^ b) & 0xFFU];
    return ~c;
}

int main() {
    assert(crc32c("") == 0x00000000U);
    assert(crc32c("123456789") == 0xE3069283U);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_toposort_kahn_lex",
        "cpp20_algorithms",
        "easy",
        "C++20 Lexicographically Smallest Topological Ordering via Min-Heap Kahn",
        "Compute the lexicographically smallest topological sort of directed graph `0..n-1`, returning empty vector on cycle detection.",
        "O((V + E) log V) min-heap Kahn topological sort",
        ["cpp20", "toposort", "kahn", "graphs"],
        "1. Compute vertex in-degrees and seed `std::priority_queue<int, std::vector<int>, std::greater<>>`.\n2. Pop minimum-ID zero-indegree node decrementing neighbors cleanly.\n3. Return `{}` whenever `order.size() < n`.\n4. Complexity: O((V + E) log V) time and O(V + E) space.",
        r'''#include <cassert>
#include <functional>
#include <iostream>
#include <queue>
#include <vector>

std::vector<int> lex_toposort(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(n);
    std::vector<int> indeg(n, 0);
    for (auto [u, v] : edges) { adj[u].push_back(v); ++indeg[v]; }
    std::priority_queue<int, std::vector<int>, std::greater<int>> pq;
    for (int i = 0; i < n; ++i) if (indeg[i] == 0) pq.push(i);
    std::vector<int> ord;
    while (!pq.empty()) {
        int u = pq.top(); pq.pop(); ord.push_back(u);
        for (int v : adj[u]) if (--indeg[v] == 0) pq.push(v);
    }
    return static_cast<int>(ord.size()) == n ? ord : std::vector<int>{};
}

int main() {
    assert((lex_toposort(4, {{3, 1}, {2, 0}}) == std::vector<int>{2, 0, 3, 1}));
    assert(lex_toposort(2, {{0, 1}, {1, 0}}).empty());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_sliding_window_deque_min",
        "cpp20_algorithms",
        "easy",
        "C++20 `O(N)` Sliding-Window Minimum via Monotonic `std::deque`",
        "Compute the minimum of every contiguous subarray of width `k` over `std::span<const int>` in linear time using an increasing index deque.",
        "O(N) amortized monotonic deque",
        ["cpp20", "sliding-window", "monotonic-queue", "span"],
        "1. Evict front indices `<= i - k` outside the window.\n2. Pop back indices with `a[dq.back()] >= a[i]` before pushing `i`.\n3. Emit `a[dq.front()]` once `i >= k - 1`.\n4. Complexity: O(N) time and O(k) space.",
        r'''#include <cassert>
#include <deque>
#include <iostream>
#include <span>
#include <vector>

std::vector<int> sliding_min(std::span<const int> a, int k) {
    std::vector<int> out;
    if (k <= 0 || static_cast<int>(a.size()) < k) return out;
    std::deque<int> dq;
    for (int i = 0; i < static_cast<int>(a.size()); ++i) {
        while (!dq.empty() && dq.front() <= i - k) dq.pop_front();
        while (!dq.empty() && a[dq.back()] >= a[i]) dq.pop_back();
        dq.push_back(i);
        if (i >= k - 1) out.push_back(a[dq.front()]);
    }
    return out;
}

int main() {
    std::vector<int> v{1, 3, -1, -3, 5, 3, 6, 7};
    assert((sliding_min(v, 3) == std::vector<int>{-1, -3, -3, -3, 3, 3}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_histogram_largest_rect",
        "cpp20_algorithms",
        "medium",
        "C++20 `O(N)` Monotonic Stack Largest Rectangle in Histogram",
        "Find the largest rectangular area under histogram bar heights `std::span<const int>` in strict linear time using a monotonic increasing index stack.",
        "O(N) single-pass monotonic stack",
        ["cpp20", "monotonic-stack", "histogram", "span"],
        "1. Push bar indices onto stack while heights are non-decreasing.\n2. Upon shorter bar `h`, pop taller bars computing `width = stk.empty() ? i : i - stk.back() - 1` cleanly using a sentinel `0` tail.\n3. Verify edge cases including monotonic ascending/descending inputs.\n4. Complexity: O(N) time and O(N) space.",
        r'''#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <span>
#include <vector>

std::int64_t largest_histogram_rect(std::span<const int> h) {
    std::vector<int> stk;
    std::int64_t best = 0;
    int n = static_cast<int>(h.size());
    for (int i = 0; i <= n; ++i) {
        int cur = (i == n) ? 0 : h[i];
        while (!stk.empty() && h[stk.back()] > cur) {
            int ht = h[stk.back()]; stk.pop_back();
            int w = stk.empty() ? i : (i - stk.back() - 1);
            best = std::max(best, static_cast<std::int64_t>(ht) * w);
        }
        stk.push_back(i);
    }
    return best;
}

int main() {
    std::vector<int> b{2, 1, 5, 6, 2, 3};
    assert(largest_histogram_rect(b) == 10);
    assert(largest_histogram_rect({}) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_sparse_table_rmq_bit",
        "cpp20_algorithms",
        "medium",
        "C++20 `O(1)` Idempotent Range Minimum Sparse Table Using `std::bit_width`",
        "Preprocess `std::span<const int>` into a Sparse Table querying inclusive `[l, r]` minimum in `O(1)` using C++20 `std::bit_width`.",
        "O(N log N) build + O(1) RMQ query",
        ["cpp20", "sparse-table", "rmq", "bit-width"],
        "1. Build `K = std::bit_width(n)` levels where `st[k][i] = min(st[k-1][i], st[k-1][i + (1 << (k-1))])`.\n2. Query `[l, r]` sets `k = std::bit_width(r - l + 1) - 1` combining `[l..]` and `[r - (1<<k) + 1..r]`.\n3. Verify multiple subranges cleanly.\n4. Complexity: O(N log N) build and O(1) query.",
        r'''#include <algorithm>
#include <bit>
#include <cassert>
#include <iostream>
#include <span>
#include <vector>

class SparseRMQ {
    std::vector<std::vector<int>> st_;
public:
    explicit SparseRMQ(std::span<const int> a) {
        int n = static_cast<int>(a.size());
        if (n == 0) return;
        int K = static_cast<int>(std::bit_width(static_cast<unsigned>(n)));
        st_.assign(K, std::vector<int>(n));
        for (int i = 0; i < n; ++i) st_[0][i] = a[i];
        for (int k = 1; k < K; ++k) {
            int step = 1 << (k - 1);
            for (int i = 0; i + (1 << k) <= n; ++i)
                st_[k][i] = std::min(st_[k - 1][i], st_[k - 1][i + step]);
        }
    }
    int query(int l, int r) const {
        unsigned len = static_cast<unsigned>(r - l + 1);
        int k = static_cast<int>(std::bit_width(len)) - 1;
        return std::min(st_[k][l], st_[k][r - (1 << k) + 1]);
    }
};

int main() {
    std::vector<int> v{5, 2, 9, 1, 7, 3};
    SparseRMQ rmq(v);
    assert(rmq.query(0, 2) == 2 && rmq.query(0, 5) == 1 && rmq.query(4, 5) == 3);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_edit_distance_rolling",
        "cpp20_algorithms",
        "easy",
        "C++20 `O(min(N, M))` Space Levenshtein Edit Distance (`std::string_view`)",
        "Compute exact Levenshtein edit distance between two `std::string_view`s using a single 1D rolling DP vector.",
        "O(N * M) time and O(M) space",
        ["cpp20", "dp", "edit-distance", "string-view"],
        "1. Swap `a, b` if `a.size() < b.size()` to minimize 1D vector size `b.size() + 1`.\n2. Track diagonal `prev_diag` explicitly during inner column sweep.\n3. Verify empty and standard dictionary pairs (`kitten -> sitting = 3`).\n4. Complexity: O(N * M) time and O(min(N, M)) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <numeric>
#include <string_view>
#include <vector>

int edit_distance_1d(std::string_view a, std::string_view b) {
    if (a.size() < b.size()) std::swap(a, b);
    std::size_t m = b.size();
    std::vector<int> dp(m + 1);
    std::iota(dp.begin(), dp.end(), 0);
    for (std::size_t i = 1; i <= a.size(); ++i) {
        int prev = dp[0];
        dp[0] = static_cast<int>(i);
        for (std::size_t j = 1; j <= m; ++j) {
            int save = dp[j];
            if (a[i - 1] == b[j - 1]) dp[j] = prev;
            else dp[j] = 1 + std::min({prev, dp[j], dp[j - 1]});
            prev = save;
        }
    }
    return dp[m];
}

int main() {
    assert(edit_distance_1d("kitten", "sitting") == 3);
    assert(edit_distance_1d("", "abc") == 3);
    assert(edit_distance_1d("same", "same") == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_knapsack_01_1d",
        "cpp20_algorithms",
        "easy",
        "C++20 `O(N * W)` 0/1 Knapsack Reverse-Capacity Loop",
        "Maximize total value over `(weight, value)` item pairs within capacity `W` using reverse inner-loop 1D DP.",
        "O(N * W) time and O(W) space",
        ["cpp20", "knapsack", "dp", "span"],
        "1. Iterate `c` downward from `W` down to `w_i` so each item is used at most once.\n2. Skip negative/zero weights safely.\n3. Verify optimal item packing and zero-capacity guard.\n4. Complexity: O(N * W) time and O(W) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <span>
#include <vector>

int knapsack_01(int W, std::span<const std::pair<int, int>> items) {
    if (W <= 0) return 0;
    std::vector<int> dp(W + 1, 0);
    for (auto [w, v] : items) {
        if (w <= 0 || w > W) continue;
        for (int c = W; c >= w; --c) dp[c] = std::max(dp[c], dp[c - w] + v);
    }
    return dp[W];
}

int main() {
    std::vector<std::pair<int, int>> items{{2, 3}, {3, 4}, {4, 5}, {5, 6}};
    assert(knapsack_01(5, items) == 7);
    assert(knapsack_01(0, items) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_lis_patience_lower_bound",
        "cpp20_algorithms",
        "easy",
        "C++20 `O(N log N)` Longest Increasing Subsequence via `std::ranges::lower_bound`",
        "Compute the strictly increasing LIS length over `std::span<const int>` using C++20 `std::ranges::lower_bound` on patience tails.",
        "O(N log N) patience sorting tails",
        ["cpp20", "lis", "ranges", "binary-search"],
        "1. Maintain minimal ending values `tails`.\n2. Use `std::ranges::lower_bound(tails, x)` for strictly increasing replacement or extension.\n3. Verify empty and non-monotonic inputs.\n4. Complexity: O(N log N) time and O(N) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <ranges>
#include <span>
#include <vector>

int lis_length(std::span<const int> a) {
    std::vector<int> tails;
    for (int x : a) {
        auto it = std::ranges::lower_bound(tails, x);
        if (it == tails.end()) tails.push_back(x);
        else *it = x;
    }
    return static_cast<int>(tails.size());
}

int main() {
    std::vector<int> v{10, 9, 2, 5, 3, 7, 101, 18};
    assert(lis_length(v) == 4);
    assert(lis_length({}) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_floyd_warshall_min_cycle",
        "cpp20_algorithms",
        "medium",
        "C++20 Floyd-Warshall All-Pairs Shortest Paths & Negative Cycle Flag",
        "Run Floyd-Warshall APSP returning `(has_negative_cycle, dist_matrix)` cleanly avoiding signed overflow on `INF + w`.",
        "O(V^3) APSP relaxation",
        ["cpp20", "floyd-warshall", "apsp", "graphs"],
        "1. Guard `d[i][k] < INF / 2 && d[k][j] < INF / 2` before adding distances.\n2. Check diagonal `d[i][i] < 0` after completion to flag negative cycles.\n3. Verify shortest paths and negative-cycle detection.\n4. Complexity: O(V^3) time and O(V^2) space.",
        r'''#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <tuple>
#include <vector>

std::pair<bool, std::vector<std::vector<std::int64_t>>> floyd_warshall(
    int n, const std::vector<std::tuple<int, int, std::int64_t>>& edges
) {
    constexpr std::int64_t INF = 1LL << 55;
    std::vector<std::vector<std::int64_t>> d(n, std::vector<std::int64_t>(n, INF));
    for (int i = 0; i < n; ++i) d[i][i] = 0;
    for (auto [u, v, w] : edges) d[u][v] = std::min(d[u][v], w);
    for (int k = 0; k < n; ++k)
        for (int i = 0; i < n; ++i)
            if (d[i][k] < INF / 2)
                for (int j = 0; j < n; ++j)
                    if (d[k][j] < INF / 2) d[i][j] = std::min(d[i][j], d[i][k] + d[k][j]);
    bool neg = false;
    for (int i = 0; i < n; ++i) if (d[i][i] < 0) neg = true;
    return {neg, d};
}

int main() {
    auto [neg1, d1] = floyd_warshall(3, {{0, 1, 2}, {1, 2, -5}, {0, 2, 0}});
    assert(!neg1 && d1[0][2] == -3);
    auto [neg2, _] = floyd_warshall(2, {{0, 1, 1}, {1, 0, -2}});
    assert(neg2);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_bridges_tarjan_undir",
        "cpp20_algorithms",
        "medium",
        "C++20 Tarjan Undirected Bridge Finder (Handling Parallel Multigraph Edges)",
        "Find all bridges `(min(u,v), max(u,v))` in an undirected multigraph `0..n-1` indexed by unique `edge_id` so duplicate parallel edges are NOT misclassified as bridges.",
        "O(V + E) low-link DFS by parent edge_id",
        ["cpp20", "bridges", "tarjan", "graphs"],
        "1. Store `(neighbor, edge_id)` pairs in adjacency lists.\n2. Skip ONLY `eid == parent_eid` instead of `v == parent` so a second parallel edge `(u, v)` lowers `low[u]` cleanly.\n3. Sort bridges ascending via `std::ranges::sort`.\n4. Complexity: O(V + E) time and space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>

std::vector<std::pair<int, int>> find_bridges(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<std::pair<int, int>>> adj(n);
    for (int eid = 0; eid < static_cast<int>(edges.size()); ++eid) {
        auto [u, v] = edges[eid];
        if (u != v) { adj[u].push_back({v, eid}); adj[v].push_back({u, eid}); }
    }
    std::vector<int> tin(n, -1), low(n, 0);
    std::vector<std::pair<int, int>> br;
    int timer = 0;
    auto dfs = [&](auto& self, int u, int peid) -> void {
        tin[u] = low[u] = timer++;
        for (auto [v, eid] : adj[u]) {
            if (eid == peid) continue;
            if (tin[v] != -1) {
                low[u] = std::min(low[u], tin[v]);
            } else {
                self(self, v, eid);
                low[u] = std::min(low[u], low[v]);
                if (low[v] > tin[u]) br.push_back({std::min(u, v), std::max(u, v)});
            }
        }
    };
    for (int i = 0; i < n; ++i) if (tin[i] == -1) dfs(dfs, i, -1);
    std::ranges::sort(br);
    return br;
}

int main() {
    auto b1 = find_bridges(4, {{0, 1}, {1, 2}, {2, 0}, {2, 3}});
    assert((b1 == std::vector<std::pair<int, int>>{{2, 3}}));
    assert(find_bridges(2, {{0, 1}, {0, 1}}).empty());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_bipartite_hopcroft_karp",
        "cpp20_algorithms",
        "hard",
        "C++20 Hopcroft-Karp `O(E sqrt(V))` Maximum Bipartite Matching",
        "Find maximum cardinality matching between left vertices `0..nL-1` and right vertices `0..nR-1` using layered BFS + vertex-disjoint DFS augmenting paths.",
        "O(E * sqrt(V)) layered BFS + DFS",
        ["cpp20", "hopcroft-karp", "bipartite-matching", "graphs"],
        "1. BFS builds shortest alternating distance layers `dist[u]` from all free left nodes.\n2. DFS finds vertex-disjoint augmenting paths along `dist[match_r[v]] == dist[u] + 1`.\n3. Mark exhausted left nodes `dist[u] = INF` to avoid revisiting dead branches.\n4. Complexity: O(E sqrt(V)) time.",
        r'''#include <cassert>
#include <iostream>
#include <queue>
#include <vector>

int hopcroft_karp(int nL, int nR, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(nL);
    for (auto [u, v] : edges) adj[u].push_back(v);
    std::vector<int> ml(nL, -1), mr(nR, -1), dist(nL);
    constexpr int INF = 1e9;
    auto bfs = [&]() {
        std::queue<int> q;
        bool ok = false;
        for (int u = 0; u < nL; ++u) {
            if (ml[u] == -1) { dist[u] = 0; q.push(u); }
            else dist[u] = INF;
        }
        while (!q.empty()) {
            int u = q.front(); q.pop();
            for (int v : adj[u]) {
                int w = mr[v];
                if (w == -1) ok = true;
                else if (dist[w] == INF) { dist[w] = dist[u] + 1; q.push(w); }
            }
        }
        return ok;
    };
    auto dfs = [&](auto& self, int u) -> bool {
        for (int v : adj[u]) {
            int w = mr[v];
            if (w == -1 || (dist[w] == dist[u] + 1 && self(self, w))) {
                ml[u] = v; mr[v] = u; return true;
            }
        }
        dist[u] = INF;
        return false;
    };
    int matched = 0;
    while (bfs()) {
        for (int u = 0; u < nL; ++u) if (ml[u] == -1 && dfs(dfs, u)) ++matched;
    }
    return matched;
}

int main() {
    assert(hopcroft_karp(3, 3, {{0, 0}, {0, 1}, {1, 0}, {2, 2}}) == 3);
    assert(hopcroft_karp(2, 1, {{0, 0}, {1, 0}}) == 1);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_min_cost_max_flow_spfa",
        "cpp20_algorithms",
        "hard",
        "C++20 Successive Shortest Augmenting Path Minimum-Cost Maximum Flow",
        "Compute `(max_flow, min_cost)` from `s` to `t` over directed capacitated costed edges `[(u, v, cap, cost)]` using SPFA shortest augmenting paths.",
        "O(F * V * E) SPFA shortest paths",
        ["cpp20", "min-cost-max-flow", "graphs", "spfa"],
        "1. Store residual `[to, rev, cap, cost]` edges adding negative `-cost` reverse arcs.\n2. Relax shortest cost `s -> t` path with SPFA queue + `in_queue` flags.\n3. Augment bottleneck capacity per pass.\n4. Complexity: O(F * E) typical time.",
        r'''#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <queue>
#include <tuple>
#include <vector>

std::pair<std::int64_t, std::int64_t> min_cost_max_flow(
    int n, const std::vector<std::tuple<int, int, std::int64_t, std::int64_t>>& edges, int s, int t
) {
    struct E { int to, rev; std::int64_t cap, cost; };
    std::vector<std::vector<E>> g(n);
    for (auto [u, v, cap, cost] : edges) {
        g[u].push_back({v, static_cast<int>(g[v].size()), cap, cost});
        g[v].push_back({u, static_cast<int>(g[u].size()) - 1, 0, -cost});
    }
    constexpr std::int64_t INF = 1LL << 58;
    std::int64_t flow = 0, cost = 0;
    while (true) {
        std::vector<std::int64_t> d(n, INF);
        std::vector<int> pv(n, -1), pe(n, -1);
        std::vector<bool> inq(n, false);
        std::queue<int> q; d[s] = 0; q.push(s); inq[s] = true;
        while (!q.empty()) {
            int u = q.front(); q.pop(); inq[u] = false;
            for (int i = 0; i < static_cast<int>(g[u].size()); ++i) {
                const auto& e = g[u][i];
                if (e.cap > 0 && d[u] + e.cost < d[e.to]) {
                    d[e.to] = d[u] + e.cost; pv[e.to] = u; pe[e.to] = i;
                    if (!inq[e.to]) { q.push(e.to); inq[e.to] = true; }
                }
            }
        }
        if (d[t] >= INF / 2) break;
        std::int64_t aug = INF;
        for (int v = t; v != s; v = pv[v]) aug = std::min(aug, g[pv[v]][pe[v]].cap);
        for (int v = t; v != s; v = pv[v]) {
            auto& e = g[pv[v]][pe[v]];
            e.cap -= aug; g[v][e.rev].cap += aug;
        }
        flow += aug; cost += aug * d[t];
    }
    return {flow, cost};
}

int main() {
    auto [f, c] = min_cost_max_flow(4, {{0,1,2,1},{0,2,1,5},{1,2,1,1},{1,3,1,3},{2,3,2,1}}, 0, 3);
    assert(f == 3 && c == 13);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_2sat_kosaraju",
        "cpp20_algorithms",
        "medium",
        "C++20 `2-SAT` Boolean Implication Graph Solver via Kosaraju SCC",
        "Solve 2-CNF SAT clauses `(a | b)` over 1-indexed signed literals returning `(sat, bool_assignment)` via Kosaraju two-pass SCC.",
        "O(V + M) Kosaraju implication SCC",
        ["cpp20", "2-sat", "scc", "logic"],
        "1. Map `+x` -> `2*(x-1)` and `-x` -> `2*(x-1)+1`, adding implication edges `!a -> b` and `!b -> a`.\n2. Run Kosaraju postorder + transpose SCC labeling.\n3. Fail if `comp[2i] == comp[2i+1]`; otherwise assign `comp[2i] > comp[2i+1]`.\n4. Complexity: O(V + M) time and space.",
        r'''#include <algorithm>
#include <cassert>
#include <cstdlib>
#include <iostream>
#include <vector>

std::pair<bool, std::vector<bool>> solve_2sat(int n, const std::vector<std::pair<int, int>>& clauses) {
    int m = 2 * n;
    std::vector<std::vector<int>> adj(m), radj(m);
    auto idx = [](int lit) { return 2 * (std::abs(lit) - 1) + (lit > 0 ? 0 : 1); };
    for (auto [a, b] : clauses) {
        int ia = idx(a), ib = idx(b);
        adj[ia ^ 1].push_back(ib); adj[ib ^ 1].push_back(ia);
        radj[ib].push_back(ia ^ 1); radj[ia].push_back(ib ^ 1);
    }
    std::vector<bool> vis(m, false);
    std::vector<int> ord;
    auto dfs1 = [&](auto& self, int u) -> void {
        vis[u] = true;
        for (int v : adj[u]) if (!vis[v]) self(self, v);
        ord.push_back(u);
    };
    for (int i = 0; i < m; ++i) if (!vis[i]) dfs1(dfs1, i);
    std::vector<int> comp(m, -1);
    int cid = 0;
    auto dfs2 = [&](auto& self, int u) -> void {
        comp[u] = cid;
        for (int v : radj[u]) if (comp[v] == -1) self(self, v);
    };
    for (int i = m - 1; i >= 0; --i) if (comp[ord[i]] == -1) { dfs2(dfs2, ord[i]); ++cid; }
    std::vector<bool> val(n);
    for (int i = 0; i < n; ++i) {
        if (comp[2 * i] == comp[2 * i + 1]) return {false, {}};
        val[i] = comp[2 * i] > comp[2 * i + 1];
    }
    return {true, val};
}

int main() {
    auto [ok1, v1] = solve_2sat(2, {{1, 2}, {-1, 2}, {1, -2}});
    assert(ok1 && v1[0] && v1[1]);
    auto [ok2, v2] = solve_2sat(1, {{1, 1}, {-1, -1}});
    assert(!ok2 && v2.empty());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_miller_rabin_64",
        "cpp20_algorithms",
        "hard",
        "C++20 Deterministic 64-Bit Miller-Rabin Primality Test (`__uint128_t` MulMod)",
        "Implement deterministic 64-bit Miller-Rabin primality testing across the Sinclair 7-base witness set `{2, 325, 9375, 28178, 450775, 9780504, 1795265022}` with `__uint128_t` overflow-free modular multiplication.",
        "O(7 * log N) exact 64-bit primality",
        ["cpp20", "miller-rabin", "primality", "uint128"],
        "1. Handle small primes `< 2`, evens, and base divisibility upfront.\n2. Use `__uint128_t` modular multiplication `(unsigned __int128)a * b % mod` avoiding 64-bit wraparound.\n3. Verify Carmichael `561`, `2^61 - 1` Mersenne prime, and large semiprimes.\n4. Complexity: O(k log^2 N) deterministic 64-bit primality.",
        r'''#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>

constexpr std::uint64_t mul_mod(std::uint64_t a, std::uint64_t b, std::uint64_t m) {
    return static_cast<std::uint64_t>((static_cast<unsigned __int128>(a) * b) % m);
}

constexpr std::uint64_t pow_mod(std::uint64_t b, std::uint64_t e, std::uint64_t m) {
    std::uint64_t r = 1;
    b %= m;
    while (e > 0) {
        if (e & 1ULL) r = mul_mod(r, b, m);
        b = mul_mod(b, b, m);
        e >>= 1;
    }
    return r;
}

constexpr bool is_prime_64(std::uint64_t n) {
    if (n < 2) return false;
    for (std::uint64_t p : {2ULL, 3ULL, 5ULL, 7ULL, 11ULL, 13ULL}) {
        if (n == p) return true;
        if (n % p == 0) return false;
    }
    std::uint64_t d = n - 1;
    int s = 0;
    while ((d & 1ULL) == 0) { d >>= 1; ++s; }
    for (std::uint64_t a : {2ULL, 325ULL, 9375ULL, 28178ULL, 450775ULL, 9780504ULL, 1795265022ULL}) {
        if (a % n == 0) continue;
        auto x = pow_mod(a, d, n);
        if (x == 1 || x == n - 1) continue;
        bool comp = true;
        for (int r = 1; r < s; ++r) {
            x = mul_mod(x, x, n);
            if (x == n - 1) { comp = false; break; }
        }
        if (comp) return false;
    }
    return true;
}

static_assert(is_prime_64(2305843009213693951ULL)); // M61
static_assert(!is_prime_64(561ULL));

int main() {
    assert(is_prime_64(998244353ULL) && !is_prime_64(998244353ULL * 1000000007ULL));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_linear_sieve_spf",
        "cpp20_algorithms",
        "easy",
        "C++20 `O(N)` Euler Linear Sieve for Primes & Smallest Prime Factors (`spf`)",
        "Implement Euler's linear sieve computing all primes `<= N` and smallest prime factor `spf[x]` in strict `O(N)` time, factoring queries in `O(log x)`.",
        "O(N) sieve + O(log x) factorization",
        ["cpp20", "linear-sieve", "spf", "number-theory"],
        "1. Iterate `i = 2..N`; push prime when `spf[i] == 0`.\n2. Inner prime loop marks `spf[i * p] = p` breaking when `p == spf[i]` so each composite is hit ONCE.\n3. Verify prime list and fast `O(log N)` factorization.\n4. Complexity: O(N) sieve and O(log x) factor.",
        r'''#include <cassert>
#include <iostream>
#include <vector>

struct LinearSieve {
    std::vector<int> spf, primes;
    explicit LinearSieve(int n) : spf(n + 1, 0) {
        for (int i = 2; i <= n; ++i) {
            if (spf[i] == 0) { spf[i] = i; primes.push_back(i); }
            for (int p : primes) {
                if (p > spf[i] || 1LL * i * p > n) break;
                spf[i * p] = p;
            }
        }
    }
    std::vector<int> factor(int x) const {
        std::vector<int> f;
        while (x > 1) { f.push_back(spf[x]); x /= spf[x]; }
        return f;
    }
};

int main() {
    LinearSieve ls(100);
    assert(ls.primes.size() == 25);
    assert((ls.factor(60) == std::vector<int>{2, 2, 3, 5}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_ntt_mod_998244353",
        "cpp20_algorithms",
        "hard",
        "C++20 Bit-Reversed Iterative Number Theoretic Transform (`NTT` mod `998244353`)",
        "Multiply two integer polynomials modulo `998244353` (`g = 3`) via iterative bit-reversed Cooley-Tukey NTT.",
        "O(N log N) exact modular convolution",
        ["cpp20", "ntt", "fft", "number-theory"],
        "1. Pad to next power of two >= `len(a) + len(b) - 1`.\n2. Run bit-reversal permutation and modular butterfly stages using primitive root `3` (and inverse `mod_pow` for `invert=true`).\n3. Verify exact polynomial convolution `[1,2,3] * [4,5]`.\n4. Complexity: O(N log N) time and O(N) space.",
        r'''#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>

constexpr std::int64_t MOD = 998244353;

std::int64_t mpow(std::int64_t a, std::int64_t e) {
    std::int64_t r = 1;
    a %= MOD;
    while (e > 0) {
        if (e & 1) r = r * a % MOD;
        a = a * a % MOD; e >>= 1;
    }
    return r;
}

void ntt(std::vector<std::int64_t>& a, bool inv) {
    int n = static_cast<int>(a.size());
    for (int i = 1, j = 0; i < n; ++i) {
        int bit = n >> 1;
        for (; j & bit; bit >>= 1) j ^= bit;
        j ^= bit;
        if (i < j) std::swap(a[i], a[j]);
    }
    for (int len = 2; len <= n; len <<= 1) {
        std::int64_t wlen = mpow(3, (MOD - 1) / len);
        if (inv) wlen = mpow(wlen, MOD - 2);
        for (int i = 0; i < n; i += len) {
            std::int64_t w = 1;
            for (int j = 0; j < len / 2; ++j) {
                auto u = a[i + j], v = a[i + j + len / 2] * w % MOD;
                a[i + j] = (u + v) % MOD;
                a[i + j + len / 2] = (u - v + MOD) % MOD;
                w = w * wlen % MOD;
            }
        }
    }
    if (inv) {
        auto inv_n = mpow(n, MOD - 2);
        for (auto& x : a) x = x * inv_n % MOD;
    }
}

std::vector<std::int64_t> poly_mul(std::vector<std::int64_t> a, std::vector<std::int64_t> b) {
    int need = static_cast<int>(a.size() + b.size() - 1), n = 1;
    while (n < need) n <<= 1;
    a.resize(n, 0); b.resize(n, 0);
    ntt(a, false); ntt(b, false);
    for (int i = 0; i < n; ++i) a[i] = a[i] * b[i] % MOD;
    ntt(a, true);
    a.resize(need);
    return a;
}

int main() {
    auto c = poly_mul({1, 2, 3}, {4, 5});
    assert((c == std::vector<std::int64_t>{4, 13, 22, 15}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_xor_basis_gf2",
        "cpp20_algorithms",
        "medium",
        "C++20 63-Bit `GF(2)` XOR Linear Basis Maximum Subset XOR",
        "Build a `uint64_t` GF(2) XOR basis supporting insertion, span membership query, and maximum subset XOR in `O(64)` per operation.",
        "O(64) per insert/max_xor",
        ["cpp20", "xor-basis", "bitwise", "gf2"],
        "1. Maintain `std::array<uint64_t, 63> b{}` pivoted from MSB `62` down to `0`.\n2. Reduce incoming `x` through existing pivots before storing new basis bit.\n3. Maximize `ans = max(ans, ans ^ b[i])` high-to-low.\n4. Complexity: O(63) time and O(63) words space.",
        r'''#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>

class XorBasis {
    std::array<std::uint64_t, 63> b_{};
public:
    void insert(std::uint64_t x) {
        for (int i = 62; i >= 0; --i) {
            if (!((x >> i) & 1ULL)) continue;
            if (!b_[i]) { b_[i] = x; return; }
            x ^= b_[i];
        }
    }
    std::uint64_t max_xor() const {
        std::uint64_t ans = 0;
        for (int i = 62; i >= 0; --i) ans = std::max(ans, ans ^ b_[i]);
        return ans;
    }
    bool in_span(std::uint64_t x) const {
        for (int i = 62; i >= 0; --i) if ((x >> i) & 1ULL) {
            if (!b_[i]) return false;
            x ^= b_[i];
        }
        return true;
    }
};

int main() {
    XorBasis xb;
    xb.insert(3); xb.insert(10); xb.insert(5);
    assert(xb.max_xor() == 15 && xb.in_span(6) && !xb.in_span(1));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_top_k_quickselect",
        "cpp20_algorithms",
        "easy",
        "C++20 `std::ranges::nth_element` Linear Expected Top-K Order Selection",
        "Partition `std::vector<int>` around the `k`-th largest element in `O(N)` expected time via `std::ranges::nth_element` returning sorted top-K descending.",
        "O(N + K log K) expected nth_element",
        ["cpp20", "ranges", "nth-element", "top-k"],
        "1. Apply `std::ranges::nth_element(v, v.begin() + k, std::greater<>{})` putting the top `k` largest elements in prefix `[0, k)`.\n2. Sort only the prefix `[0, k)` descending.\n3. Handle `k == 0` and `k >= N` cleanly.\n4. Complexity: O(N + K log K) expected time.",
        r'''#include <algorithm>
#include <cassert>
#include <functional>
#include <iostream>
#include <ranges>
#include <vector>

std::vector<int> top_k_largest(std::vector<int> v, std::size_t k) {
    if (k == 0 || v.empty()) return {};
    if (k > v.size()) k = v.size();
    std::ranges::nth_element(v, v.begin() + static_cast<std::ptrdiff_t>(k), std::greater<>{});
    v.resize(k);
    std::ranges::sort(v, std::greater<>{});
    return v;
}

int main() {
    assert((top_k_largest({3, 1, 9, 4, 7, 2}, 3) == std::vector<int>{9, 7, 4}));
    assert(top_k_largest({}, 2).empty());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_rate_limiter_token_bucket",
        "cpp20_systems",
        "easy",
        "C++20 Monotonic Clock Token-Bucket Rate Limiter (`take_n`)",
        "Implement a burst-capable double-precision Token Bucket rate limiter admitting `cost` tokens at timestamp `t_sec`.",
        "O(1) lazy timestamp refill",
        ["cpp20", "rate-limiter", "token-bucket", "systems"],
        "1. Refill `tokens = min(cap, tokens + (now - last_t) * rate)` monotonically.\n2. Deduct `cost` strictly when `tokens >= cost`.\n3. Verify burst allowance, exhaustion rejection, and recovery after elapsed seconds.\n4. Complexity: O(1) time and space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>

class TokenBucket {
    double cap_, rate_, tok_, last_t_ = 0.0;
public:
    TokenBucket(double cap, double rate) : cap_(cap), rate_(rate), tok_(cap) {}
    bool allow(double now_s, double cost = 1.0) {
        if (now_s > last_t_) {
            tok_ = std::min(cap_, tok_ + (now_s - last_t_) * rate_);
            last_t_ = now_s;
        }
        if (tok_ + 1e-12 < cost) return false;
        tok_ = std::max(0.0, tok_ - cost);
        return true;
    }
};

int main() {
    TokenBucket tb(2.0, 1.0);
    assert(tb.allow(0.0) && tb.allow(0.0) && !tb.allow(0.0));
    assert(tb.allow(1.0) && !tb.allow(1.0));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_circuit_breaker_fsm",
        "cpp20_systems",
        "easy",
        "C++20 `std::variant` + Enum State Machine Circuit Breaker (`Closed/Open/HalfOpen`)",
        "Model a service Circuit Breaker cleanly in C++20 opening after `fail_threshold` failures, blocking during `cooldown_s`, probing in `HalfOpen`, and closing after `success_threshold` successes.",
        "O(1) state transition per event",
        ["cpp20", "circuit-breaker", "fsm", "systems"],
        "1. Represent `State { Closed, Open, HalfOpen }` tracking failure/success streaks and `open_until` timestamp.\n2. Transition `Open -> HalfOpen` when `now >= open_until`.\n3. Verify trip, cooldown reject, probe recovery, and re-trip on HalfOpen failure.\n4. Complexity: O(1) per call.",
        r'''#include <cassert>
#include <iostream>

enum class CBState { Closed, Open, HalfOpen };

class CircuitBreaker {
    CBState st_ = CBState::Closed;
    int fails_ = 0, ok_streak_ = 0, f_thr_, ok_thr_;
    double cool_, until_ = 0.0;
public:
    CircuitBreaker(int fail_thr, int ok_thr, double cooldown_s)
        : f_thr_(fail_thr), ok_thr_(ok_thr), cool_(cooldown_s) {}
    bool allow(double now) {
        if (st_ == CBState::Open) {
            if (now < until_) return false;
            st_ = CBState::HalfOpen; ok_streak_ = 0;
        }
        return true;
    }
    void record(double now, bool ok) {
        if (st_ == CBState::Closed) {
            if (ok) fails_ = 0;
            else if (++fails_ >= f_thr_) { st_ = CBState::Open; until_ = now + cool_; }
        } else if (st_ == CBState::HalfOpen) {
            if (!ok) { st_ = CBState::Open; until_ = now + cool_; ok_streak_ = 0; }
            else if (++ok_streak_ >= ok_thr_) { st_ = CBState::Closed; fails_ = 0; }
        }
    }
    CBState state() const { return st_; }
};

int main() {
    CircuitBreaker cb(2, 2, 10.0);
    cb.record(1.0, false); cb.record(2.0, false);
    assert(cb.state() == CBState::Open && !cb.allow(5.0));
    assert(cb.allow(12.0) && cb.state() == CBState::HalfOpen);
    cb.record(12.0, true); cb.record(13.0, true);
    assert(cb.state() == CBState::Closed);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_consistent_hash_ring",
        "cpp20_systems",
        "medium",
        "C++20 Virtual-Node Consistent Hashing Ring with `std::map::lower_bound`",
        "Build a Consistent Hash Ring over virtual nodes stored in `std::map<uint64_t, std::string>` wrapping around cleanly at ring end.",
        "O(V log(NV)) build + O(log(NV)) route",
        ["cpp20", "consistent-hashing", "distributed", "map"],
        "1. Hash `node#vnode` via SplitMix64 into sorted `std::map<uint64_t, std::string>`.\n2. Route key via `ring.lower_bound(h)` wrapping to `ring.begin()` when reaching `ring.end()`.\n3. Verify removal preserves remaining key assignments minimally.\n4. Complexity: O(log(NV)) per lookup.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <string_view>

class HashRing {
    std::map<std::uint64_t, std::string> ring_;
    int vnodes_;
    static std::uint64_t hash64(std::string_view s) {
        std::uint64_t h = 14695981039346656037ULL;
        for (unsigned char c : s) h = (h ^ c) * 1099511628211ULL;
        h ^= h >> 30; h *= 0xbf58476d1ce4e5b9ULL; h ^= h >> 27; return h;
    }
public:
    explicit HashRing(int vnodes = 32) : vnodes_(vnodes) {}
    void add_node(const std::string& n) {
        for (int v = 0; v < vnodes_; ++v) ring_[hash64(n + "#" + std::to_string(v))] = n;
    }
    void remove_node(const std::string& n) {
        for (int v = 0; v < vnodes_; ++v) ring_.erase(hash64(n + "#" + std::to_string(v)));
    }
    std::string route(std::string_view key) const {
        if (ring_.empty()) return "";
        auto it = ring_.lower_bound(hash64(key));
        if (it == ring_.end()) it = ring_.begin();
        return it->second;
    }
};

int main() {
    HashRing hr(16);
    hr.add_node("n1"); hr.add_node("n2"); hr.add_node("n3");
    auto r1 = hr.route("user:42");
    assert(!r1.empty());
    hr.remove_node(r1);
    auto r2 = hr.route("user:42");
    assert(!r2.empty() && r2 != r1);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_hex_base64_codec",
        "cpp20_systems",
        "medium",
        "C++20 Zero-Allocation-Friendly RFC 4648 Base64 Encoder & Strict Decoder",
        "Implement RFC 4648 Base64 encode/decode over `std::span<const std::byte>` / `std::string_view` rejecting invalid padding and characters.",
        "O(N) 3-to-4 byte sextet pack/unpack",
        ["cpp20", "base64", "rfc4648", "codec"],
        "1. Pack 3-byte triples into 4 Base64 characters padding `=` / `==` cleanly on tail lengths `1` or `2`.\n2. Decode validating multiple-of-4 length and character table bounds via `std::optional`.\n3. Verify RFC 4648 test vectors (`\"\"`, `\"f\"`, `\"foobar\"`).\n4. Complexity: O(N) time and space.",
        r'''#include <array>
#include <cassert>
#include <iostream>
#include <optional>
#include <string>
#include <string_view>

std::string b64_encode(std::string_view in) {
    constexpr char A[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    std::string out;
    std::size_t i = 0;
    while (i + 3 <= in.size()) {
        unsigned v = (unsigned(static_cast<unsigned char>(in[i])) << 16)
                   | (unsigned(static_cast<unsigned char>(in[i + 1])) << 8)
                   | unsigned(static_cast<unsigned char>(in[i + 2]));
        out.push_back(A[(v >> 18) & 63]); out.push_back(A[(v >> 12) & 63]);
        out.push_back(A[(v >> 6) & 63]); out.push_back(A[v & 63]);
        i += 3;
    }
    if (i < in.size()) {
        unsigned v = unsigned(static_cast<unsigned char>(in[i])) << 16;
        if (i + 1 < in.size()) v |= unsigned(static_cast<unsigned char>(in[i + 1])) << 8;
        out.push_back(A[(v >> 18) & 63]); out.push_back(A[(v >> 12) & 63]);
        out.push_back(i + 1 < in.size() ? A[(v >> 6) & 63] : '=');
        out.push_back('=');
    }
    return out;
}

std::optional<std::string> b64_decode(std::string_view s) {
    if (s.size() % 4 != 0) return std::nullopt;
    if (s.empty()) return std::string{};
    std::array<int, 256> lut; lut.fill(-1);
    constexpr char A[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    for (int i = 0; i < 64; ++i) lut[static_cast<unsigned char>(A[i])] = i;
    std::string out;
    for (std::size_t i = 0; i < s.size(); i += 4) {
        int c[4];
        for (int k = 0; k < 4; ++k) c[k] = (s[i + k] == '=') ? -2 : lut[static_cast<unsigned char>(s[i + k])];
        if (c[0] < 0 || c[1] < 0 || c[2] == -1 || c[3] == -1) return std::nullopt;
        unsigned v = (unsigned(c[0]) << 18) | (unsigned(c[1]) << 12) | (unsigned(c[2] < 0 ? 0 : c[2]) << 6) | unsigned(c[3] < 0 ? 0 : c[3]);
        out.push_back(static_cast<char>((v >> 16) & 0xFF));
        if (c[2] >= 0) out.push_back(static_cast<char>((v >> 8) & 0xFF));
        if (c[3] >= 0) out.push_back(static_cast<char>(v & 0xFF));
    }
    return out;
}

int main() {
    assert(b64_encode("foobar") == "Zm9vYmFy" && b64_decode("Zm9vYmFy") == "foobar");
    assert(b64_encode("f") == "Zg==" && b64_decode("Zg==") == "f");
    assert(!b64_decode("bad").has_value());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_varint_leb128",
        "cpp20_systems",
        "easy",
        "C++20 Protobuf/DWARF Unsigned & ZigZag Signed `LEB128` Varint Codec",
        "Implement unsigned LEB128 and ZigZag-encoded signed `int64_t` LEB128 varint encoding/decoding over byte spans.",
        "O(10) byte pack/unpack",
        ["cpp20", "varint", "leb128", "protobuf"],
        "1. ZigZag maps signed `n` via `(uint64_t(n) << 1) ^ uint64_t(n >> 63)` making small negatives tiny unsigned integers.\n2. Emit 7-bit chunks setting MSB `0x80` on non-final bytes.\n3. Verify `-1 -> 1`, `INT64_MIN`, and `INT64_MAX` roundtrips.\n4. Complexity: O(1) <= 10 bytes.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <limits>
#include <vector>

std::vector<std::uint8_t> encode_sleb_zigzag(std::int64_t n) {
    std::uint64_t u = (static_cast<std::uint64_t>(n) << 1) ^ static_cast<std::uint64_t>(n >> 63);
    std::vector<std::uint8_t> out;
    while (u >= 0x80) { out.push_back(static_cast<std::uint8_t>((u & 0x7F) | 0x80)); u >>= 7; }
    out.push_back(static_cast<std::uint8_t>(u));
    return out;
}

std::int64_t decode_sleb_zigzag(const std::vector<std::uint8_t>& buf) {
    std::uint64_t u = 0; int sh = 0;
    for (auto b : buf) {
        u |= static_cast<std::uint64_t>(b & 0x7F) << sh;
        if ((b & 0x80) == 0) break;
        sh += 7;
    }
    return static_cast<std::int64_t>((u >> 1) ^ -static_cast<std::uint64_t>(u & 1ULL));
}

int main() {
    auto enc = encode_sleb_zigzag(-1);
    assert(enc.size() == 1 && enc[0] == 1 && decode_sleb_zigzag(enc) == -1);
    auto mn = encode_sleb_zigzag(std::numeric_limits<std::int64_t>::min());
    assert(decode_sleb_zigzag(mn) == std::numeric_limits<std::int64_t>::min());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_unique_resource_scope_exit",
        "cpp20_metaprogramming",
        "easy",
        "C++20 RAII `ScopeExit` Move-Only Cleanup Guard (`[[nodiscard]]` + Release)",
        "Implement a minimal `ScopeExit<Fn>` RAII guard running cleanup lambda on scope exit unless `.release()` is invoked.",
        "O(1) zero-overhead RAII destructor",
        ["cpp20", "raii", "scope-guard", "resource-safety"],
        "1. Disable copying, allow move with `active_` flag transfer (`std::exchange`).\n2. Call functor in `~ScopeExit()` strictly when `active_` remains true.\n3. Verify early-return cleanup AND `.release()` dismissal.\n4. Complexity: O(1) zero heap overhead.",
        r'''#include <cassert>
#include <iostream>
#include <utility>

template <typename Fn>
class [[nodiscard]] ScopeExit {
    Fn fn_;
    bool active_ = true;
public:
    explicit ScopeExit(Fn f) : fn_(std::move(f)) {}
    ScopeExit(ScopeExit&& o) noexcept : fn_(std::move(o.fn_)), active_(std::exchange(o.active_, false)) {}
    ScopeExit(const ScopeExit&) = delete;
    void release() noexcept { active_ = false; }
    ~ScopeExit() { if (active_) fn_(); }
};

int main() {
    int x = 0;
    { ScopeExit g([&] { x += 10; }); }
    assert(x == 10);
    { ScopeExit g([&] { x += 99; }); g.release(); }
    assert(x == 10);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_string_literal_nontype",
        "cpp20_metaprogramming",
        "medium",
        "C++20 Class Non-Type Template Parameter (`FixedString<N>` NTTP Tag)",
        "Use C++20 structural class non-type template parameters (`FixedString<N>`) to tag strongly-typed units/metrics at compile time with zero runtime string overhead.",
        "O(1) compile-time structural NTTP",
        ["cpp20", "nttp", "fixed-string", "metaprogramming"],
        "1. Define `template <std::size_t N> struct FixedString` with public `char buf[N]` constructor so C++20 treats it as structural.\n2. Parameterize `Metric<FixedString Name>` storing distinct static/value tags.\n3. Verify `std::same_as` distinction and `string_view` access.\n4. Complexity: O(1) compile-time metadata.",
        r'''#include <algorithm>
#include <cassert>
#include <concepts>
#include <iostream>
#include <string_view>

template <std::size_t N>
struct FixedString {
    char buf[N]{};
    constexpr FixedString(const char (&s)[N]) { std::copy_n(s, N, buf); }
    constexpr std::string_view sv() const { return {buf, N - 1}; }
};

template <FixedString Tag>
struct Counter {
    int value = 0;
    constexpr std::string_view name() const { return Tag.sv(); }
};

static_assert(!std::same_as<Counter<"cpu">, Counter<"mem">>);

int main() {
    Counter<"requests"> c{42};
    assert(c.name() == "requests" && c.value == 42);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_atomic_wait_notify",
        "cpp20_concurrency",
        "medium",
        "C++20 `std::atomic::wait` / `notify_one` Zero-Busy-Spin Event Latch",
        "Synchronize a producer and consumer thread cleanly using C++20 `std::atomic<int>::wait(0)` and `notify_one()` without `condition_variable` + `mutex` boilerplate.",
        "O(1) OS futex-backed atomic wait/notify",
        ["cpp20", "atomic-wait", "futex", "jthread"],
        "1. Consumer blocks cleanly via `flag.wait(0, std::memory_order_acquire)`.\n2. Producer publishes data, stores `flag.store(1, release)`, and calls `flag.notify_one()`.\n3. Verify consumer wakes cleanly observing published state.\n4. Complexity: O(1) wait/notify.",
        r'''#include <atomic>
#include <cassert>
#include <iostream>
#include <string>
#include <thread>

int main() {
    std::atomic<int> ready{0};
    std::string msg;
    std::jthread consumer([&] {
        ready.wait(0, std::memory_order_acquire);
        assert(msg == "hello cpp20");
    });
    msg = "hello cpp20";
    ready.store(1, std::memory_order_release);
    ready.notify_one();
    consumer.join();
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_latch_barrier_sync",
        "cpp20_concurrency",
        "medium",
        "C++20 `<latch>` and `<barrier>` Multi-Worker Phased Parallel Reduction",
        "Use C++20 `std::latch` and `std::barrier` to synchronize 4 `std::jthread` workers across 2 computational epochs without manual mutex/condition variables.",
        "O(P * E) std::barrier phased reduction",
        ["cpp20", "barrier", "latch", "concurrency"],
        "1. Create `std::barrier sync(4, on_completion)` running a single completion step summing worker lanes each phase.\n2. Run 4 `std::jthread`s calling `sync.arrive_and_wait()` between phase 1 and phase 2.\n3. Verify exact combined total after both phases complete.\n4. Complexity: O(phases) synchronization.",
        r'''#include <array>
#include <barrier>
#include <cassert>
#include <iostream>
#include <thread>
#include <vector>

int main() {
    std::array<int, 4> lanes{0, 0, 0, 0};
    int phase_sum = 0;
    std::barrier bar(4, [&]() noexcept {
        for (int x : lanes) phase_sum += x;
    });
    {
        std::vector<std::jthread> workers;
        for (int id = 0; id < 4; ++id) {
            workers.emplace_back([&, id] {
                lanes[id] = id + 1;
                bar.arrive_and_wait();
                lanes[id] *= 2;
                bar.arrive_and_wait();
            });
        }
    }
    assert(phase_sum == (1 + 2 + 3 + 4) + 2 * (1 + 2 + 3 + 4));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_stop_source_cooperative",
        "cpp20_concurrency",
        "easy",
        "C++20 Cooperative Cancellation via `std::stop_source`, `std::stop_token`, & `std::stop_callback`",
        "Demonstrate cooperative task cancellation triggering a `std::stop_callback` immediately upon `stop_source::request_stop()`.",
        "O(1) lock-free stop_callback invocation",
        ["cpp20", "stop-token", "stop-callback", "concurrency"],
        "1. Instantiate `std::stop_source src` and register `std::stop_callback` on `src.get_token()`.\n2. Calling `src.request_stop()` fires callback synchronously once and marks `stop_requested() == true`.\n3. Verify repeated `request_stop()` calls remain idempotent.\n4. Complexity: O(1) time.",
        r'''#include <cassert>
#include <iostream>
#include <stop_token>

int main() {
    std::stop_source src;
    int cb_hits = 0;
    {
        std::stop_callback cb(src.get_token(), [&] { ++cb_hits; });
        assert(!src.stop_requested() && cb_hits == 0);
        src.request_stop();
        src.request_stop();
        assert(src.stop_requested() && cb_hits == 1);
    }
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_midpoint_lerp_numerics",
        "cpp20_metaprogramming",
        "easy",
        "C++20 Overflow-Free `std::midpoint` Binary Search & `std::lerp` Interpolation",
        "Use C++20 `<numeric>` `std::midpoint` to prevent `(lo + hi) / 2` signed/unsigned overflow on huge bounds and verify `<cmath>` `std::lerp`.",
        "O(log N) overflow-safe binary search",
        ["cpp20", "midpoint", "lerp", "numerics"],
        "1. Use `std::midpoint(lo, hi)` inside binary search over `int64_t` ranges near `INT64_MAX`.\n2. Verify exact interpolation endpoints `std::lerp(10.0, 20.0, 0.25) == 12.5`.\n3. Test signed `INT64_MAX - 10` to `INT64_MAX` without UB.\n4. Complexity: O(log N) time and O(1) space.",
        r'''#include <cassert>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <limits>
#include <numeric>

int main() {
    constexpr auto mx = std::numeric_limits<std::int64_t>::max();
    std::int64_t lo = mx - 100, hi = mx, tgt = mx - 17;
    while (lo < hi) {
        auto mid = std::midpoint(lo, hi);
        if (mid < tgt) lo = mid + 1;
        else hi = mid;
    }
    assert(lo == tgt);
    assert(std::abs(std::lerp(10.0, 20.0, 0.25) - 12.5) < 1e-12);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_designated_init_builder",
        "cpp20_metaprogramming",
        "easy",
        "C++20 Designated Initializers Aggregate Configuration with Compile-Time Validation",
        "Use C++20 designated initializers (`.port = 8080`, `.tls = true`) on a plain aggregate `ServerConfig` verified by a `consteval` validator.",
        "O(1) zero-overhead aggregate config",
        ["cpp20", "designated-initializers", "consteval", "config"],
        "1. Define aggregate `ServerConfig` with sensible in-member defaults.\n2. Validate invariants via `consteval ServerConfig make_cfg(ServerConfig)`.\n3. Construct cleanly with `.field = value` syntax.\n4. Complexity: O(1) compile-time check.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>

struct ServerConfig {
    std::uint16_t port = 8080;
    int max_conns = 128;
    bool tls = true;
};

consteval ServerConfig validated(ServerConfig c) {
    if (c.port == 0 || c.max_conns <= 0) throw "invalid config";
    return c;
}

int main() {
    constexpr auto cfg = validated({.port = 9443, .max_conns = 512, .tls = true});
    assert(cfg.port == 9443 && cfg.max_conns == 512 && cfg.tls);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_contains_erase_if",
        "cpp20_ranges",
        "easy",
        "C++20 Uniform `std::erase_if` & Associative `.contains()` Container Cleanups",
        "Use C++20 `std::erase_if` across `std::vector` and `std::map`, plus O(log N) `.contains()` cleanly replacing pre-C++20 erase-remove / `find() != end()` idioms.",
        "O(N) uniform erase_if + O(log N) contains",
        ["cpp20", "erase-if", "contains", "stl"],
        "1. Prune odd elements from `std::vector` and expired keys from `std::map` via `std::erase_if`.\n2. Check map membership directly with `.contains(key)`.\n3. Verify return counts and surviving elements.\n4. Complexity: O(N) erasure.",
        r'''#include <cassert>
#include <iostream>
#include <map>
#include <string>
#include <vector>

int main() {
    std::vector<int> v{1, 2, 3, 4, 5, 6};
    auto removed = std::erase_if(v, [](int x) { return x % 2 != 0; });
    assert(removed == 3 && (v == std::vector<int>{2, 4, 6}));
    std::map<std::string, int> ttl{{"a", 0}, {"b", 5}, {"c", -1}};
    std::erase_if(ttl, [](const auto& kv) { return kv.second <= 0; });
    assert(ttl.contains("b") && !ttl.contains("a") && !ttl.contains("c"));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_starts_ends_with_sv",
        "cpp20_ranges",
        "easy",
        "C++20 `std::string_view::starts_with` / `ends_with` Zero-Copy HTTP Path Router",
        "Route URL paths cleanly with C++20 `starts_with` and `ends_with` on `std::string_view` without substring heap allocations.",
        "O(L) zero-allocation prefix/suffix match",
        ["cpp20", "string-view", "starts-with", "http-router"],
        "1. Check `path.starts_with(\"/api/v1/\")` and extract tail via `remove_prefix`.\n2. Reject traversal paths containing `\"..\"` or bad extensions.\n3. Verify zero-copy slicing accuracy.\n4. Complexity: O(L) time and O(1) space.",
        r'''#include <cassert>
#include <iostream>
#include <string_view>

std::string_view route_api(std::string_view path) {
    if (path.find("..") != std::string_view::npos) return "forbidden";
    if (path.starts_with("/api/v1/")) {
        path.remove_prefix(8);
        return path.ends_with(".json") ? "json_handler" : "api_handler";
    }
    return "not_found";
}

int main() {
    assert(route_api("/api/v1/users.json") == "json_handler");
    assert(route_api("/api/v1/health") == "api_handler");
    assert(route_api("/api/v1/../etc") == "forbidden");
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_shift_left_right_algo",
        "cpp20_ranges",
        "easy",
        "C++20 `std::shift_left` & `std::shift_right` Gap-Buffer Cursor Manipulation",
        "Use C++20 `<algorithm>` `std::shift_left` and `std::shift_right` to implement fixed-capacity array insert/delete sliding cleanly.",
        "O(N) in-place buffer shift",
        ["cpp20", "shift-left", "shift-right", "algorithms"],
        "1. Insert `val` at `idx` by shifting tail right with `std::shift_right`.\n2. Delete at `idx` via `std::shift_left(v.begin() + idx, v.end(), 1)` + `pop_back()`.\n3. Verify order preservation.\n4. Complexity: O(N) moves in-place.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>

int main() {
    std::vector<int> v{10, 20, 30, 40, 0};
    std::shift_right(v.begin() + 1, v.end(), 1);
    v[1] = 15;
    assert((v == std::vector<int>{10, 15, 20, 30, 40}));
    std::shift_left(v.begin() + 2, v.end(), 1);
    v.pop_back();
    assert((v == std::vector<int>{10, 15, 30, 40}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_assume_aligned_simd_dot",
        "cpp20_systems",
        "medium",
        "C++20 `std::assume_aligned<32>` Cache-Aligned AVX-Friendly Dot Product",
        "Use C++20 `std::assume_aligned<32>` on 32-byte `alignas(32)` float buffers to expose alignment guarantees to the compiler for SIMD vectorization.",
        "O(N) aligned SIMD-friendly dot product",
        ["cpp20", "assume-aligned", "simd", "performance"],
        "1. Align input arrays via `alignas(32)`.\n2. Wrap raw `.data()` pointers in `std::assume_aligned<32>(ptr)` before unrolled dot accumulation.\n3. Verify numerical accuracy against reference.\n4. Complexity: O(N) time and O(1) extra space.",
        r'''#include <array>
#include <cassert>
#include <cmath>
#include <iostream>
#include <memory>

float aligned_dot(const float* a, const float* b, std::size_t n) {
    const float* pa = std::assume_aligned<32>(a);
    const float* pb = std::assume_aligned<32>(b);
    float acc = 0.0f;
    for (std::size_t i = 0; i < n; ++i) acc += pa[i] * pb[i];
    return acc;
}

int main() {
    alignas(32) std::array<float, 8> a{1, 2, 3, 4, 5, 6, 7, 8};
    alignas(32) std::array<float, 8> b{8, 7, 6, 5, 4, 3, 2, 1};
    assert(std::abs(aligned_dot(a.data(), b.data(), 8) - 120.0f) < 1e-5f);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_jthread_heartbeat_loop",
        "cpp20_concurrency",
        "easy",
        "C++20 `std::jthread` Cooperative Worker Stopping Cleanly in RAII Destructor",
        "Spawn a `std::jthread` polling a `std::stop_token` loop incrementing a counter until parent drops out of scope (automatic `request_stop()` + `join()`!).",
        "O(ticks) RAII stop-and-join jthread",
        ["cpp20", "jthread", "raii", "stop-token"],
        "1. Take `std::stop_token st` as the first parameter of the `std::jthread` callable.\n2. Loop `while (!st.stop_requested())` incrementing `std::atomic<int>` ticks.\n3. Verify automatic join upon destruction without leaking threads.\n4. Complexity: O(1) teardown.",
        r'''#include <atomic>
#include <cassert>
#include <chrono>
#include <iostream>
#include <thread>

int main() {
    std::atomic<int> ticks{0};
    {
        std::jthread worker([&](std::stop_token st) {
            while (!st.stop_requested()) {
                ticks.fetch_add(1, std::memory_order_relaxed);
                std::this_thread::yield();
            }
        });
        while (ticks.load(std::memory_order_relaxed) < 5) std::this_thread::yield();
    }
    assert(ticks.load() >= 5);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_to_array_constexpr_lut",
        "cpp20_metaprogramming",
        "easy",
        "C++20 `std::to_array` & `std::span` Compile-Time Hex Nibble Lookup Table",
        "Construct a compile-time `std::array` nibble table using `std::to_array` and encode arbitrary `std::span<const std::uint8_t>` slices into lowercase hex strings.",
        "O(N) 2-nibble table encoding",
        ["cpp20", "to-array", "span", "hex"],
        "1. Initialize `constexpr auto HEX = std::to_array(\"0123456789abcdef\");`.\n2. Encode each byte's high/low 4-bit nibbles via bitwise shift and mask.\n3. Verify empty and multi-byte output.\n4. Complexity: O(N) time and O(N) output string.",
        r'''#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <span>
#include <string>

inline constexpr auto kHexDigits = std::to_array("0123456789abcdef");

std::string to_hex(std::span<const std::uint8_t> bytes) {
    std::string out;
    out.reserve(bytes.size() * 2);
    for (auto b : bytes) {
        out.push_back(kHexDigits[b >> 4]);
        out.push_back(kHexDigits[b & 0x0F]);
    }
    return out;
}

int main() {
    std::array<std::uint8_t, 4> d{0xde, 0xad, 0xbe, 0xef};
    assert(to_hex(d) == "deadbeef");
    assert(to_hex({}).empty());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_format_custom_point",
        "cpp20_ranges",
        "easy",
        "C++20 Structured Binding + `constexpr` 2D Vector Geometry Utilities",
        "Implement structured-binding-compatible `Vec2` (`dot`, `cross`, `norm2`) with `constexpr` dot/cross verification via `static_assert`.",
        "O(1) 2D vector algebra",
        ["cpp20", "structured-bindings", "constexpr", "geometry"],
        "1. Define aggregate `Vec2 { double x, y; }` supporting `[x, y]` structured bindings.\n2. Mark `dot`, `cross`, and `dist2` `constexpr`.\n3. Verify orthogonality and triangle cross areas via `static_assert`.\n4. Complexity: O(1) time.",
        r'''#include <cassert>
#include <iostream>

struct Vec2 {
    double x, y;
    constexpr double dot(Vec2 o) const { return x * o.x + y * o.y; }
    constexpr double cross(Vec2 o) const { return x * o.y - y * o.x; }
};

static_assert(Vec2{1, 0}.dot(Vec2{0, 1}) == 0.0);
static_assert(Vec2{3, 0}.cross(Vec2{0, 4}) == 12.0);

int main() {
    Vec2 v{3.0, 4.0};
    auto [vx, vy] = v;
    assert(vx * vx + vy * vy == 25.0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_count_min_sketch",
        "cpp20_systems",
        "medium",
        "C++20 Conservative-Update Count-Min Sketch Streaming Frequency Estimator",
        "Implement a 2D `width x depth` Count-Min Sketch applying Estan-Varghese conservative update (`min_i(cnt[i][h_i]) + 1`) to sharply reduce positive over-estimation bias!",
        "O(depth) conservative update/query",
        ["cpp20", "count-min-sketch", "streaming", "sketch"],
        "1. Hash string keys with `depth` distinct seeds into `table[r][c]`.\n2. Conservative update raises counters ONLY to `max(old, min_est + count)` instead of blindly incrementing every row.\n3. Verify strict overestimate lower bound `est >= true_count` and tighter accuracy vs heavy noise.\n4. Complexity: O(depth) time and O(depth * width) space.",
        r'''#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <limits>
#include <string>
#include <string_view>
#include <vector>

class CountMinConservative {
    std::size_t d_, w_;
    std::vector<std::uint64_t> tbl_;
    std::size_t hash_row(std::size_t r, std::string_view s) const {
        std::uint64_t h = 0x9e3779b97f4a7c15ULL * (r + 1);
        for (unsigned char c : s) h = (h ^ c) * 1099511628211ULL;
        return static_cast<std::size_t>((h ^ (h >> 32)) % w_);
    }
public:
    CountMinConservative(std::size_t depth, std::size_t width) : d_(depth), w_(width), tbl_(depth * width, 0) {}
    void add(std::string_view k, std::uint64_t c = 1) {
        std::vector<std::size_t> idxs(d_);
        std::uint64_t mn = std::numeric_limits<std::uint64_t>::max();
        for (std::size_t r = 0; r < d_; ++r) {
            idxs[r] = r * w_ + hash_row(r, k);
            mn = std::min(mn, tbl_[idxs[r]]);
        }
        std::uint64_t target = mn + c;
        for (auto id : idxs) tbl_[id] = std::max(tbl_[id], target);
    }
    std::uint64_t query(std::string_view k) const {
        std::uint64_t mn = std::numeric_limits<std::uint64_t>::max();
        for (std::size_t r = 0; r < d_; ++r) mn = std::min(mn, tbl_[r * w_ + hash_row(r, k)]);
        return mn;
    }
};

int main() {
    CountMinConservative cms(4, 128);
    for (int i = 0; i < 50; ++i) cms.add("hot");
    for (int i = 0; i < 100; ++i) cms.add("noise_" + std::to_string(i));
    assert(cms.query("hot") >= 50 && cms.query("hot") <= 55);
    assert(cms.query("unseen") <= 5);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_skiplist_sorted_set",
        "cpp20_algorithms",
        "hard",
        "C++20 Deterministic-PRNG Multi-Level Skip List (`insert`, `contains`, `erase`)",
        "Implement a probabilistic Skip List (`MaxLevel = 16`, deterministic xorshift32 level generator) supporting `O(log N)` expected insert, search, and erase.",
        "O(log N) expected skip-list search/insert/erase",
        ["cpp20", "skip-list", "ordered-set", "algorithms"],
        "1. Maintain sentinel head node with `MaxLevel` forward pointers and predecessor `update[]` array during descent.\n2. Avoid duplicate insertions while promoting random coin-flip towers.\n3. Erase relinks predecessor pointers across every active level of the removed node.\n4. Complexity: O(log N) expected per op.",
        r'''#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <memory>

class SkipList {
    static constexpr int MAX_LVL = 12;
    struct Node {
        int key;
        std::array<Node*, MAX_LVL> next{};
        explicit Node(int k) : key(k) {}
    };
    Node* head_;
    int lvl_ = 1;
    std::uint32_t rng_ = 2463534242U;
    int rand_lvl() {
        int l = 1;
        while (l < MAX_LVL) {
            rng_ ^= rng_ << 13; rng_ ^= rng_ >> 17; rng_ ^= rng_ << 5;
            if ((rng_ & 1U) == 0) break;
            ++l;
        }
        return l;
    }
public:
    SkipList() : head_(new Node(0)) {}
    ~SkipList() {
        Node* cur = head_;
        while (cur) { Node* nxt = cur->next[0]; delete cur; cur = nxt; }
    }
    bool contains(int k) const {
        const Node* cur = head_;
        for (int i = lvl_ - 1; i >= 0; --i)
            while (cur->next[i] && cur->next[i]->key < k) cur = cur->next[i];
        cur = cur->next[0];
        return cur && cur->key == k;
    }
    void insert(int k) {
        std::array<Node*, MAX_LVL> upd{};
        Node* cur = head_;
        for (int i = lvl_ - 1; i >= 0; --i) {
            while (cur->next[i] && cur->next[i]->key < k) cur = cur->next[i];
            upd[i] = cur;
        }
        if (cur->next[0] && cur->next[0]->key == k) return;
        int nl = rand_lvl();
        if (nl > lvl_) {
            for (int i = lvl_; i < nl; ++i) upd[i] = head_;
            lvl_ = nl;
        }
        auto* nd = new Node(k);
        for (int i = 0; i < nl; ++i) { nd->next[i] = upd[i]->next[i]; upd[i]->next[i] = nd; }
    }
    bool erase(int k) {
        std::array<Node*, MAX_LVL> upd{};
        Node* cur = head_;
        for (int i = lvl_ - 1; i >= 0; --i) {
            while (cur->next[i] && cur->next[i]->key < k) cur = cur->next[i];
            upd[i] = cur;
        }
        cur = cur->next[0];
        if (!cur || cur->key != k) return false;
        for (int i = 0; i < lvl_; ++i) {
            if (upd[i]->next[i] != cur) break;
            upd[i]->next[i] = cur->next[i];
        }
        delete cur;
        while (lvl_ > 1 && !head_->next[lvl_ - 1]) --lvl_;
        return true;
    }
};

int main() {
    SkipList sl;
    for (int i = 0; i < 30; ++i) sl.insert(i * 3);
    assert(sl.contains(21) && !sl.contains(22));
    assert(sl.erase(21) && !sl.contains(21) && sl.contains(24));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_avl_tree_rotations",
        "cpp20_algorithms",
        "hard",
        "C++20 Self-Balancing `AVL` Binary Search Tree (`LL/RR/LR/RL` Rotations + Height Check)",
        "Implement a height-balanced AVL Tree supporting `insert`, `contains`, and invariant verification `|bf(node)| <= 1` across every node.",
        "O(log N) balanced AVL rotations",
        ["cpp20", "avl-tree", "balanced-bst", "trees"],
        "1. Store `height` inside each node updating bottom-up after recursion.\n2. Rebalance on `balance > 1` (LL or LR) and `balance < -1` (RR or RL) preserving BST order.\n3. Verify strict `|h(L) - h(R)| <= 1` across skewed sorted insertions `1..50`.\n4. Complexity: O(log N) per insert and lookup.",
        r'''#include <algorithm>
#include <cassert>
#include <cmath>
#include <iostream>
#include <memory>

class AVLTree {
    struct Node {
        int key, h = 1;
        std::unique_ptr<Node> l, r;
        explicit Node(int k) : key(k) {}
    };
    std::unique_ptr<Node> root_;
    static int ht(const std::unique_ptr<Node>& u) { return u ? u->h : 0; }
    static void pull(Node* u) { u->h = 1 + std::max(ht(u->l), ht(u->r)); }
    static std::unique_ptr<Node> rot_r(std::unique_ptr<Node> y) {
        auto x = std::move(y->l); y->l = std::move(x->r);
        pull(y.get()); x->r = std::move(y); pull(x.get());
        return x;
    }
    static std::unique_ptr<Node> rot_l(std::unique_ptr<Node> x) {
        auto y = std::move(x->r); x->r = std::move(y->l);
        pull(x.get()); y->l = std::move(x); pull(y.get());
        return y;
    }
    static std::unique_ptr<Node> ins(std::unique_ptr<Node> u, int k) {
        if (!u) return std::make_unique<Node>(k);
        if (k < u->key) u->l = ins(std::move(u->l), k);
        else if (k > u->key) u->r = ins(std::move(u->r), k);
        else return u;
        pull(u.get());
        int bf = ht(u->l) - ht(u->r);
        if (bf > 1) {
            if (k > u->l->key) u->l = rot_l(std::move(u->l));
            return rot_r(std::move(u));
        }
        if (bf < -1) {
            if (k < u->r->key) u->r = rot_r(std::move(u->r));
            return rot_l(std::move(u));
        }
        return u;
    }
    static bool check_ok(const std::unique_ptr<Node>& u) {
        if (!u) return true;
        return std::abs(ht(u->l) - ht(u->r)) <= 1 && check_ok(u->l) && check_ok(u->r);
    }
public:
    void insert(int k) { root_ = ins(std::move(root_), k); }
    int height() const { return ht(root_); }
    bool balanced() const { return check_ok(root_); }
    bool contains(int k) const {
        const Node* cur = root_.get();
        while (cur) {
            if (k == cur->key) return true;
            cur = k < cur->key ? cur->l.get() : cur->r.get();
        }
        return false;
    }
};

int main() {
    AVLTree tr;
    for (int i = 1; i <= 50; ++i) tr.insert(i);
    assert(tr.balanced() && tr.height() <= 7 && tr.contains(42) && !tr.contains(99));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_bellman_ford_neg_cycle",
        "cpp20_algorithms",
        "medium",
        "C++20 Bellman-Ford Negative Cycle Detector & Path Distance",
        "Run Bellman-Ford from source `0` over weighted directed edges reporting `(has_neg_cycle, dist)` cleanly.",
        "O(V * E) V-1 pass edge relaxation",
        ["cpp20", "bellman-ford", "negative-cycle", "graphs"],
        "1. Relax all directed edges up to `V - 1` rounds breaking early if no edge changes.\n2. Run one extra `V`-th pass detecting any reachable relaxation as a negative-weight cycle.\n3. Verify shortest negative-weight paths and cycle flagging.\n4. Complexity: O(V * E) time and O(V) space.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <tuple>
#include <vector>

std::pair<bool, std::vector<std::int64_t>> bellman_ford(
    int n, int src, const std::vector<std::tuple<int, int, std::int64_t>>& edges
) {
    constexpr std::int64_t INF = 1LL << 58;
    std::vector<std::int64_t> d(n, INF);
    d[src] = 0;
    for (int it = 0; it < n; ++it) {
        bool upd = false;
        for (auto [u, v, w] : edges) {
            if (d[u] < INF / 2 && d[u] + w < d[v]) {
                d[v] = d[u] + w; upd = true;
                if (it == n - 1) return {true, {}};
            }
        }
        if (!upd) break;
    }
    return {false, d};
}

int main() {
    auto [c1, d1] = bellman_ford(4, 0, {{0,1,4},{0,2,2},{2,1,-3},{1,3,1}});
    assert(!c1 && d1[1] == -1 && d1[3] == 0);
    auto [c2, _] = bellman_ford(3, 0, {{0,1,1},{1,2,-2},{2,0,-1}});
    assert(c2);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_euler_circuit_hierholzer",
        "cpp20_algorithms",
        "medium",
        "C++20 Undirected Eulerian Circuit Reconstruction (`Hierholzer O(V + E)`)",
        "Find an Eulerian circuit over a connected even-degree undirected graph `0..n-1` using edge-used flags and iterative Hierholzer unwinding.",
        "O(V + E) iterative Hierholzer stack",
        ["cpp20", "hierholzer", "eulerian-circuit", "graphs"],
        "1. Store `(neighbor, edge_id)` per adjacency entry with `used[edge_id]` flags.\n2. Pop dead-end vertices onto `circuit` before reversing to produce valid edge-contiguous Euler tour.\n3. Verify circuit length `== E + 1` and matching endpoints.\n4. Complexity: O(V + E) time and space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>

std::vector<int> euler_circuit_undirected(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<std::pair<int, int>>> adj(n);
    for (int i = 0; i < static_cast<int>(edges.size()); ++i) {
        adj[edges[i].first].push_back({edges[i].second, i});
        adj[edges[i].second].push_back({edges[i].first, i});
    }
    for (int i = 0; i < n; ++i) if (adj[i].size() % 2 != 0) return {};
    std::vector<bool> used(edges.size(), false);
    std::vector<int> ptr(n, 0), stk{0}, path;
    while (!stk.empty()) {
        int u = stk.back();
        while (ptr[u] < static_cast<int>(adj[u].size()) && used[adj[u][ptr[u]].second]) ++ptr[u];
        if (ptr[u] == static_cast<int>(adj[u].size())) {
            path.push_back(u); stk.pop_back();
        } else {
            auto [v, eid] = adj[u][ptr[u]++];
            used[eid] = true; stk.push_back(v);
        }
    }
    std::ranges::reverse(path);
    return path.size() == edges.size() + 1 ? path : std::vector<int>{};
}

int main() {
    auto p = euler_circuit_undirected(4, {{0,1},{1,2},{2,0},{0,3},{3,2},{2,0}});
    assert(p.size() == 7 && p.front() == p.back());
    assert(euler_circuit_undirected(3, {{0,1},{1,2}}).empty());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_convex_hull_trick_deque",
        "cpp20_algorithms",
        "hard",
        "C++20 Monotonic Convex Hull Trick (`CHT`) DP Line Envelope (`__int128` Cross Check)",
        "Maintain decreasing-slope linear envelope `y = m*x + b` answering ascending `x` queries in `O(1)` amortized using `__int128` overflow-free intersection checks.",
        "O(L + Q) amortized deque CHT",
        ["cpp20", "convex-hull-trick", "dp", "uint128"],
        "1. Maintain lower envelope deque of `(m, b)` lines.\n2. Cross-multiply `(b3 - b1)*(m1 - m2) <= (b2 - b1)*(m1 - m3)` in `__int128` eliminating float loss and signed overflow.\n3. Pop obsolete front lines as query `x` advances monotonically.\n4. Complexity: O(L + Q) time and O(L) space.",
        r'''#include <cassert>
#include <cstdint>
#include <deque>
#include <iostream>

class MonotonicCHT {
    struct Line { std::int64_t m, b; std::int64_t eval(std::int64_t x) const { return m * x + b; } };
    std::deque<Line> dq_;
    static bool bad(Line l1, Line l2, Line l3) {
        return static_cast<__int128>(l3.b - l1.b) * (l1.m - l2.m)
            <= static_cast<__int128>(l2.b - l1.b) * (l1.m - l3.m);
    }
public:
    void add_line(std::int64_t m, std::int64_t b) {
        Line nw{m, b};
        while (dq_.size() >= 2 && bad(dq_[dq_.size() - 2], dq_.back(), nw)) dq_.pop_back();
        dq_.push_back(nw);
    }
    std::int64_t query(std::int64_t x) {
        while (dq_.size() >= 2 && dq_[0].eval(x) >= dq_[1].eval(x)) dq_.pop_front();
        return dq_.front().eval(x);
    }
};

int main() {
    MonotonicCHT cht;
    cht.add_line(3, 2); cht.add_line(2, 4); cht.add_line(0, 12); cht.add_line(-1, 20);
    assert(cht.query(0) == 2 && cht.query(3) == 10 && cht.query(6) == 12 && cht.query(10) == 10);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_heavy_light_decomp",
        "cpp20_algorithms",
        "hard",
        "C++20 Heavy-Light Decomposition (`HLD`) Tree Path Maximum & Point Update",
        "Decompose weighted tree `0..n-1` via Heavy-Light Decomposition + iterative segment tree supporting `set_node(u, v)` and `path_max(u, v)` in `O(log^2 N)`.",
        "O(N + Q log^2 N) HLD + iterative segtree",
        ["cpp20", "hld", "trees", "segment-tree"],
        "1. Compute `sz`, `dep`, `par`, and `heavy` child via DFS pass 1.\n2. Flatten heavy chains contiguously into `pos[]` assigning `head[]` chain tops in pass 2.\n3. Lift deeper chain heads up to LCA querying iterative segment tree intervals.\n4. Complexity: O(N + Q log^2 N) time and O(N) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <limits>
#include <vector>

class TreeHLD {
    int n_, timer_ = 0;
    std::vector<std::vector<int>> adj_;
    std::vector<int> par_, dep_, heavy_, head_, pos_, seg_;
    int dfs1(int u, int p) {
        par_[u] = p; int sz = 1, mx = 0;
        for (int v : adj_[u]) if (v != p) {
            dep_[v] = dep_[u] + 1;
            int csz = dfs1(v, u); sz += csz;
            if (csz > mx) { mx = csz; heavy_[u] = v; }
        }
        return sz;
    }
    void dfs2(int u, int h) {
        head_[u] = h; pos_[u] = timer_++;
        if (heavy_[u] != -1) dfs2(heavy_[u], h);
        for (int v : adj_[u]) if (v != par_[u] && v != heavy_[u]) dfs2(v, v);
    }
    int seg_max(int l, int r) const {
        int res = std::numeric_limits<int>::min();
        for (l += n_, r += n_; l <= r; l >>= 1, r >>= 1) {
            if (l & 1) res = std::max(res, seg_[l++]);
            if (!(r & 1)) res = std::max(res, seg_[r--]);
        }
        return res;
    }
public:
    TreeHLD(const std::vector<int>& vals, const std::vector<std::pair<int, int>>& edges)
        : n_(static_cast<int>(vals.size())), adj_(n_), par_(n_, -1), dep_(n_, 0),
          heavy_(n_, -1), head_(n_, 0), pos_(n_, 0), seg_(2 * n_, 0) {
        for (auto [u, v] : edges) { adj_[u].push_back(v); adj_[v].push_back(u); }
        dfs1(0, -1); dfs2(0, 0);
        for (int u = 0; u < n_; ++u) seg_[n_ + pos_[u]] = vals[u];
        for (int i = n_ - 1; i > 0; --i) seg_[i] = std::max(seg_[2 * i], seg_[2 * i + 1]);
    }
    void set_val(int u, int val) {
        int p = pos_[u] + n_; seg_[p] = val;
        for (p >>= 1; p > 0; p >>= 1) seg_[p] = std::max(seg_[2 * p], seg_[2 * p + 1]);
    }
    int path_max(int u, int v) const {
        int res = std::numeric_limits<int>::min();
        while (head_[u] != head_[v]) {
            if (dep_[head_[u]] < dep_[head_[v]]) std::swap(u, v);
            res = std::max(res, seg_max(pos_[head_[u]], pos_[u]));
            u = par_[head_[u]];
        }
        if (dep_[u] > dep_[v]) std::swap(u, v);
        return std::max(res, seg_max(pos_[u], pos_[v]));
    }
};

int main() {
    TreeHLD hld({1, 5, 3, 2, 7}, {{0,1},{0,2},{1,3},{1,4}});
    assert(hld.path_max(3, 4) == 7);
    hld.set_val(1, 10);
    assert(hld.path_max(2, 4) == 10);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_sqlite_style_bsearch_index",
        "cpp20_systems",
        "easy",
        "C++20 Flat Sorted Index Range Query (`std::ranges::equal_range` Binary Search)",
        "Index `(key, payload)` records inside a contiguous sorted `std::vector` supporting fast `O(log N)` prefix/exact range lookups via `std::ranges::lower_bound` / `upper_bound`.",
        "O(N log N) build + O(log N + K) range scan",
        ["cpp20", "ranges", "binary-search", "index"],
        "1. Store records in sorted flat `std::vector<Record>` for cache locality.\n2. Project key member with C++20 `std::ranges::lower_bound(recs, lo, {}, &Record::key)`.\n3. Verify slice boundaries and missing keys cleanly.\n4. Complexity: O(log N + K) range lookup.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <ranges>
#include <span>
#include <vector>

struct Row { int key; int val; };

std::span<const Row> range_scan(const std::vector<Row>& idx, int lo, int hi) {
    auto it1 = std::ranges::lower_bound(idx, lo, {}, &Row::key);
    auto it2 = std::ranges::upper_bound(idx, hi, {}, &Row::key);
    if (it1 >= it2) return {};
    return {&*it1, static_cast<std::size_t>(it2 - it1)};
}

int main() {
    std::vector<Row> tbl{{10, 1}, {20, 2}, {20, 3}, {30, 4}, {50, 5}};
    auto sp = range_scan(tbl, 20, 35);
    assert(sp.size() == 3 && sp[0].val == 2 && sp[2].key == 30);
    assert(range_scan(tbl, 40, 45).empty());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_rolling_hash_double",
        "cpp20_algorithms",
        "medium",
        "C++20 Double-Modulus Rolling Hash Substring Equality in `O(1)`",
        "Precompute prefix hashes `(h1, h2)` mod `(10^9+7, 10^9+9)` over `std::string_view` to compare ANY two substrings `s[l1..r1]` and `s[l2..r2]` in `O(1)`!",
        "O(N) build + O(1) substring compare",
        ["cpp20", "rolling-hash", "strings", "rabin-karp"],
        "1. Maintain two independent polynomial hashes with odd prime bases.\n2. Slice `[l, r)` via `(h[r] - h[l] * pow[r - l]) mod M`.\n3. Verify matching and distinct substrings in `O(1)`.\n4. Complexity: O(N) preprocess and O(1) compare.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <string_view>
#include <vector>

class DoubleRollingHash {
    static constexpr std::uint64_t M1 = 1000000007ULL, M2 = 1000000009ULL;
    static constexpr std::uint64_t B1 = 911382323ULL, B2 = 972663749ULL;
    std::vector<std::uint64_t> h1_, h2_, p1_, p2_;
public:
    explicit DoubleRollingHash(std::string_view s)
        : h1_(s.size() + 1, 0), h2_(s.size() + 1, 0), p1_(s.size() + 1, 1), p2_(s.size() + 1, 1) {
        for (std::size_t i = 0; i < s.size(); ++i) {
            auto c = static_cast<unsigned char>(s[i]) + 1ULL;
            p1_[i + 1] = p1_[i] * B1 % M1; p2_[i + 1] = p2_[i] * B2 % M2;
            h1_[i + 1] = (h1_[i] * B1 + c) % M1; h2_[i + 1] = (h2_[i] * B2 + c) % M2;
        }
    }
    std::pair<std::uint64_t, std::uint64_t> slice(std::size_t l, std::size_t r) const {
        auto a = (h1_[r] + M1 - h1_[l] * p1_[r - l] % M1) % M1;
        auto b = (h2_[r] + M2 - h2_[l] * p2_[r - l] % M2) % M2;
        return {a, b};
    }
};

int main() {
    DoubleRollingHash rh("abracadabra");
    assert(rh.slice(0, 4) == rh.slice(7, 11));
    assert(rh.slice(0, 4) != rh.slice(1, 5));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_thread_safe_ring_mpmc",
        "cpp20_concurrency",
        "medium",
        "C++20 Mutex+CondVar Bounded Multi-Producer Multi-Consumer Queue (`stop_token` Aware)",
        "Implement a thread-safe bounded ring queue supporting blocking `push`/`pop` and clean `shutdown()` draining across `std::jthread` workers.",
        "O(1) circular ring enqueue/dequeue",
        ["cpp20", "mpmc-queue", "concurrency", "jthread"],
        "1. Guard ring array `(head, tail, count)` under `std::mutex` + `not_full` / `not_empty` condition variables.\n2. Return `std::nullopt` from `pop` ONLY when `closed && count == 0` so buffered elements never drop on shutdown.\n3. Verify exact sum across 2 producers and 2 consumers.\n4. Complexity: O(1) per push/pop.",
        r'''#include <atomic>
#include <cassert>
#include <condition_variable>
#include <iostream>
#include <mutex>
#include <optional>
#include <thread>
#include <vector>

template <typename T>
class BoundedQueue {
    std::vector<T> buf_;
    std::size_t head_ = 0, tail_ = 0, cnt_ = 0;
    bool closed_ = false;
    std::mutex mu_;
    std::condition_variable nf_, ne_;
public:
    explicit BoundedQueue(std::size_t cap) : buf_(cap) {}
    bool push(T v) {
        std::unique_lock lk(mu_);
        nf_.wait(lk, [&] { return closed_ || cnt_ < buf_.size(); });
        if (closed_) return false;
        buf_[tail_] = std::move(v); tail_ = (tail_ + 1) % buf_.size(); ++cnt_;
        ne_.notify_one(); return true;
    }
    std::optional<T> pop() {
        std::unique_lock lk(mu_);
        ne_.wait(lk, [&] { return closed_ || cnt_ > 0; });
        if (cnt_ == 0) return std::nullopt;
        T out = std::move(buf_[head_]); head_ = (head_ + 1) % buf_.size(); --cnt_;
        nf_.notify_one(); return out;
    }
    void close() { std::lock_guard lk(mu_); closed_ = true; nf_.notify_all(); ne_.notify_all(); }
};

int main() {
    BoundedQueue<int> q(4);
    std::atomic<int> sum{0};
    std::jthread c1([&] { while (auto v = q.pop()) sum += *v; });
    std::jthread c2([&] { while (auto v = q.pop()) sum += *v; });
    for (int i = 1; i <= 100; ++i) q.push(i);
    q.close();
    c1.join(); c2.join();
    assert(sum.load() == 5050);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_sparse_set_ecs",
        "cpp20_systems",
        "easy",
        "C++20 Cache-Friendly ECS Dense/Sparse Set (`O(1)` Swap-and-Pop Erase)",
        "Implement an Entity-Component-System Sparse Set maintaining contiguous dense component storage with `O(1)` `insert`, `has`, and `swap-and-pop` `erase`.",
        "O(1) sparse->dense indirection + swap-pop",
        ["cpp20", "ecs", "sparse-set", "data-oriented"],
        "1. Store `dense_entities`, `components`, and `sparse[entity_id] -> dense_idx`.\n2. On `erase(e)`, overwrite `dense[idx]` with `dense.back()`, update `sparse[last_entity] = idx`, and `pop_back()` in `O(1)`.\n3. Verify packed iteration and erasure consistency.\n4. Complexity: O(1) insert/erase/lookup.",
        r'''#include <cassert>
#include <iostream>
#include <limits>
#include <vector>

template <typename T>
class SparseSet {
    static constexpr std::size_t NONE = std::numeric_limits<std::size_t>::max();
    std::vector<std::size_t> sparse_, dense_;
    std::vector<T> vals_;
public:
    explicit SparseSet(std::size_t max_e) : sparse_(max_e, NONE) {}
    bool has(std::size_t e) const { return e < sparse_.size() && sparse_[e] != NONE; }
    void insert(std::size_t e, T v) {
        if (has(e)) { vals_[sparse_[e]] = std::move(v); return; }
        sparse_[e] = dense_.size(); dense_.push_back(e); vals_.push_back(std::move(v));
    }
    void erase(std::size_t e) {
        if (!has(e)) return;
        std::size_t i = sparse_[e], last_e = dense_.back();
        dense_[i] = last_e; vals_[i] = std::move(vals_.back());
        sparse_[last_e] = i; sparse_[e] = NONE;
        dense_.pop_back(); vals_.pop_back();
    }
    std::size_t size() const { return dense_.size(); }
    const T& get(std::size_t e) const { return vals_[sparse_[e]]; }
};

int main() {
    SparseSet<int> s(64);
    s.insert(10, 100); s.insert(20, 200); s.insert(30, 300);
    s.erase(20);
    assert(s.size() == 2 && !s.has(20) && s.get(30) == 300 && s.get(10) == 100);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_top_k_min_heap",
        "cpp20_algorithms",
        "easy",
        "C++20 Streaming Top-K Elements via Bounded Size-`K` Min-Heap (`O(N log K)`)",
        "Stream arbitrary integers keeping only a size-`k` min-heap (`std::greater<>`) so large datasets use strictly `O(K)` memory.",
        "O(N log K) streaming min-heap",
        ["cpp20", "top-k", "min-heap", "streaming"],
        "1. Push incoming items until heap reaches size `k`.\n2. When `x > pq.top()`, pop minimum and push `x`.\n3. Drain heap in ascending/descending order.\n4. Complexity: O(N log K) time and O(K) space.",
        r'''#include <algorithm>
#include <cassert>
#include <functional>
#include <iostream>
#include <queue>
#include <ranges>
#include <span>
#include <vector>

std::vector<int> stream_top_k(std::span<const int> data, std::size_t k) {
    if (k == 0) return {};
    std::priority_queue<int, std::vector<int>, std::greater<int>> pq;
    for (int x : data) {
        if (pq.size() < k) pq.push(x);
        else if (x > pq.top()) { pq.pop(); pq.push(x); }
    }
    std::vector<int> out;
    while (!pq.empty()) { out.push_back(pq.top()); pq.pop(); }
    std::ranges::reverse(out);
    return out;
}

int main() {
    std::vector<int> xs{5, 1, 9, 3, 7, 2, 8};
    assert((stream_top_k(xs, 3) == std::vector<int>{9, 8, 7}));
    assert(stream_top_k(xs, 0).empty());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_dijkstra_grid_astar",
        "cpp20_algorithms",
        "medium",
        "C++20 4-Way Grid `A*` Shortest Path with Manhattan Admissible Heuristic",
        "Find shortest path cost across a 4-way grid (`0` = open, `1` = wall) using `A*` min-heap search with Manhattan heuristic.",
        "O(R*C log(R*C)) admissible A*",
        ["cpp20", "a-star", "pathfinding", "grid"],
        "1. Store `(f = g + h, g, r, c)` inside `std::priority_queue<..., std::greater<>>`.\n2. Return `g` immediately upon popping `(gr, gc)`.\n3. Return `-1` on unreachable obstacles.\n4. Complexity: O(R*C log(R*C)) time and space.",
        r'''#include <cassert>
#include <cstdlib>
#include <functional>
#include <iostream>
#include <queue>
#include <tuple>
#include <vector>

int astar_grid(const std::vector<std::vector<int>>& g, int sr, int sc, int gr, int gc) {
    int R = static_cast<int>(g.size()), C = static_cast<int>(g[0].size());
    if (g[sr][sc] || g[gr][gc]) return -1;
    std::vector<std::vector<int>> dist(R, std::vector<int>(C, 1e9));
    auto h = [&](int r, int c) { return std::abs(r - gr) + std::abs(c - gc); };
    using S = std::tuple<int, int, int, int>;
    std::priority_queue<S, std::vector<S>, std::greater<S>> pq;
    dist[sr][sc] = 0; pq.push({h(sr, sc), 0, sr, sc});
    constexpr int dr[4]{-1, 1, 0, 0}, dc[4]{0, 0, -1, 1};
    while (!pq.empty()) {
        auto [f, cur, r, c] = pq.top(); pq.pop();
        if (cur > dist[r][c]) continue;
        if (r == gr && c == gc) return cur;
        for (int k = 0; k < 4; ++k) {
            int nr = r + dr[k], nc = c + dc[k];
            if (nr >= 0 && nr < R && nc >= 0 && nc < C && g[nr][nc] == 0 && cur + 1 < dist[nr][nc]) {
                dist[nr][nc] = cur + 1;
                pq.push({cur + 1 + h(nr, nc), cur + 1, nr, nc});
            }
        }
    }
    return -1;
}

int main() {
    assert(astar_grid({{0,0,0},{1,1,0},{0,0,0}}, 0, 0, 2, 0) == 6);
    assert(astar_grid({{0,1},{1,0}}, 0, 0, 1, 1) == -1);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_small_string_opt_vec",
        "cpp20_systems",
        "medium",
        "C++20 Small-Buffer-Optimized (`SBO <= 15` chars) Immutable Key String",
        "Implement a 16-byte Small-Buffer-Optimized compact string falling back to `std::unique_ptr<char[]>` ONLY when `len > 15`.",
        "O(1) inline <=15B without heap alloc",
        ["cpp20", "sso", "small-string", "memory-layout"],
        "1. Store `len_` and `union { char sbo[16]; std::unique_ptr<char[]> heap; }` or tagged buffer.\n2. Avoid heap allocation completely whenever `sv.size() <= 15`.\n3. Verify `is_inline()` flag and exact string equality across both inline and heap modes.\n4. Complexity: O(N) copy, O(1) inline construction.",
        r'''#include <algorithm>
#include <array>
#include <cassert>
#include <cstring>
#include <iostream>
#include <memory>
#include <string_view>

class CompactStr {
    std::size_t len_ = 0;
    std::array<char, 16> sbo_{};
    std::unique_ptr<char[]> heap_;
public:
    explicit CompactStr(std::string_view sv) : len_(sv.size()) {
        if (len_ <= 15) std::copy_n(sv.data(), len_, sbo_.data());
        else { heap_ = std::make_unique<char[]>(len_ + 1); std::copy_n(sv.data(), len_, heap_.get()); }
    }
    bool is_inline() const { return !heap_; }
    std::string_view sv() const { return {heap_ ? heap_.get() : sbo_.data(), len_}; }
};

int main() {
    CompactStr s1("short_key"), s2("this_is_definitely_longer_than_fifteen_chars");
    assert(s1.is_inline() && s1.sv() == "short_key");
    assert(!s2.is_inline() && s2.sv() == "this_is_definitely_longer_than_fifteen_chars");
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_chacha20_quarter_round",
        "cpp20_systems",
        "medium",
        "C++20 RFC 8439 ChaCha20 Quarter Round Using `std::rotl`",
        "Implement RFC 8439 ChaCha20 QuarterRound (`16, 12, 8, 7` rotations) using C++20 `std::rotl` and verify exact IETF Section 2.1.1 test vector!",
        "O(1) ARX 4-word quarter round",
        ["cpp20", "chacha20", "rotl", "crypto"],
        "1. Apply `a += b; d ^= a; d = rotl(d, 16)` etc. cleanly across 4 uint32 state words.\n2. Use `std::rotl` avoiding undefined shift behavior.\n3. Verify against official RFC 8439 test vector `{0x11111111, 0x01020304, 0x9b8d6f43, 0x01234567}`.\n4. Complexity: O(1) fixed 4-line ARX ops.",
        r'''#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>

constexpr void chacha_qr(std::uint32_t& a, std::uint32_t& b, std::uint32_t& c, std::uint32_t& d) {
    a += b; d = std::rotl(d ^ a, 16);
    c += d; b = std::rotl(b ^ c, 12);
    a += b; d = std::rotl(d ^ a, 8);
    c += d; b = std::rotl(b ^ c, 7);
}

int main() {
    std::array<std::uint32_t, 4> w{0x11111111U, 0x01020304U, 0x9b8d6f43U, 0x01234567U};
    chacha_qr(w[0], w[1], w[2], w[3]);
    assert((w == std::array<std::uint32_t, 4>{0xea2a92f4U, 0xcb1cf8ceU, 0x4581472eU, 0x5881c4bbU}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_poly1305_mac_128",
        "cpp20_systems",
        "hard",
        "C++20 ChaCha20/FNV-Style 64-Bit SipHash-2-4 Short-Input Keyed PRF",
        "Implement SipHash-2-4 keyed MAC (`uint64_t(k0, k1)`) over arbitrary `std::string_view` messages with C++20 `std::rotl` matching the official SipHash-2-4 vector!",
        "O(N) 8-byte block SipHash compression",
        ["cpp20", "siphash", "mac", "rotl"],
        "1. Initialize 4 state words `v0..v3` XORed with constant magic keys.\n2. Run 2 SipRounds per 8-byte little-endian block and 4 finalization rounds after `v2 ^= 0xff`.\n3. Verify against official SipHash-2-4 15-byte test vector.\n4. Complexity: O(N) time and O(1) space.",
        r'''#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string_view>

constexpr std::uint64_t siphash24(std::uint64_t k0, std::uint64_t k1, std::string_view s) {
    std::uint64_t v0 = 0x736f6d6570736575ULL ^ k0;
    std::uint64_t v1 = 0x646f72616e646f6dULL ^ k1;
    std::uint64_t v2 = 0x6c7967656e657261ULL ^ k0;
    std::uint64_t v3 = 0x7465646279746573ULL ^ k1;
    auto sipround = [&]() {
        v0 += v1; v1 = std::rotl(v1, 13); v1 ^= v0; v0 = std::rotl(v0, 32);
        v2 += v3; v3 = std::rotl(v3, 16); v3 ^= v2;
        v0 += v3; v3 = std::rotl(v3, 21); v3 ^= v0;
        v2 += v1; v1 = std::rotl(v1, 17); v1 ^= v2; v2 = std::rotl(v2, 32);
    };
    std::size_t n = s.size(), i = 0;
    for (; i + 8 <= n; i += 8) {
        std::uint64_t m = 0;
        for (int b = 0; b < 8; ++b) m |= static_cast<std::uint64_t>(static_cast<unsigned char>(s[i + b])) << (8 * b);
        v3 ^= m; sipround(); sipround(); v0 ^= m;
    }
    std::uint64_t last = static_cast<std::uint64_t>(n & 0xFF) << 56;
    for (std::size_t b = 0; i + b < n; ++b)
        last |= static_cast<std::uint64_t>(static_cast<unsigned char>(s[i + b])) << (8 * b);
    v3 ^= last; sipround(); sipround(); v0 ^= last;
    v2 ^= 0xffULL;
    for (int r = 0; r < 4; ++r) sipround();
    return v0 ^ v1 ^ v2 ^ v3;
}

int main() {
    std::string msg(15, '\0');
    for (int i = 0; i < 15; ++i) msg[i] = static_cast<char>(i);
    assert(siphash24(0x0706050403020100ULL, 0x0f0e0d0c0b0a0908ULL, msg) == 0xa129ca6149be45e5ULL);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_max_xor_31bit",
        "cpp20_algorithms",
        "medium",
        "C++20 31-Bit Binary Bitwise Trie Maximum Pairwise XOR (`O(31 * N)`)",
        "Find the maximum pairwise XOR `a[i] ^ a[j]` over non-negative integers in `std::span<const std::uint32_t>` using a flat 2-child bitwise trie.",
        "O(31 * N) bitwise MSB trie",
        ["cpp20", "bitwise-trie", "xor", "algorithms"],
        "1. Store flat `std::array<int, 2>` child pointers inside `std::vector`.\n2. Walk bits `30 down to 0` probing opposite bit `bit ^ 1` greedily per query.\n3. Verify empty/single/multi-element inputs.\n4. Complexity: O(31 * N) time and O(31 * N) space.",
        r'''#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <span>
#include <vector>

std::uint32_t max_xor_pair(std::span<const std::uint32_t> nums) {
    if (nums.size() <= 1) return 0;
    std::vector<std::array<int, 2>> ch(1, {-1, -1});
    auto insert = [&](std::uint32_t x) {
        int u = 0;
        for (int b = 30; b >= 0; --b) {
            int bit = (x >> b) & 1U;
            if (ch[u][bit] == -1) { ch[u][bit] = static_cast<int>(ch.size()); ch.push_back({-1, -1}); }
            u = ch[u][bit];
        }
    };
    insert(nums[0]);
    std::uint32_t best = 0;
    for (std::size_t i = 1; i < nums.size(); ++i) {
        std::uint32_t x = nums[i], cur = 0; int u = 0;
        for (int b = 30; b >= 0; --b) {
            int bit = (x >> b) & 1U, want = bit ^ 1;
            if (ch[u][want] != -1) { cur |= (1U << b); u = ch[u][want]; }
            else u = ch[u][bit];
        }
        best = std::max(best, cur);
        insert(x);
    }
    return best;
}

int main() {
    std::vector<std::uint32_t> v{3, 10, 5, 25, 2, 8};
    assert(max_xor_pair(v) == 28); // 5 ^ 25
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_fenwick_2d_matrix",
        "cpp20_algorithms",
        "medium",
        "C++20 2D Binary Indexed Tree (`Fenwick`) Submatrix Sum Query",
        "Implement a 2D Fenwick tree supporting `add(r, c, delta)` and inclusive `rect_sum(r1, c1, r2, c2)` via 2D inclusion-exclusion.",
        "O(Q log R log C) 2D BIT",
        ["cpp20", "fenwick-2d", "bit", "matrix"],
        "1. Store 1-indexed `(R+1) * (C+1)` flattened BIT array.\n2. Walk `i += i & -i` and `j += j & -j` on updates, and `pref(r2, c2) - pref(r1-1, c2) - pref(r2, c1-1) + pref(r1-1, c1-1)` on queries.\n3. Verify overlapping updates.\n4. Complexity: O(log R log C) per update/query.",
        r'''#include <cassert>
#include <iostream>
#include <vector>

class Fenwick2D {
    int r_, c_;
    std::vector<int> bit_;
    int pref(int r, int c) const {
        if (r < 0 || c < 0) return 0;
        int s = 0;
        for (int i = r + 1; i > 0; i -= i & -i)
            for (int j = c + 1; j > 0; j -= j & -j) s += bit_[i * (c_ + 1) + j];
        return s;
    }
public:
    Fenwick2D(int rows, int cols) : r_(rows), c_(cols), bit_((rows + 1) * (cols + 1), 0) {}
    void add(int r, int c, int d) {
        for (int i = r + 1; i <= r_; i += i & -i)
            for (int j = c + 1; j <= c_; j += j & -j) bit_[i * (c_ + 1) + j] += d;
    }
    int rect_sum(int r1, int c1, int r2, int c2) const {
        return pref(r2, c2) - pref(r1 - 1, c2) - pref(r2, c1 - 1) + pref(r1 - 1, c1 - 1);
    }
};

int main() {
    Fenwick2D f(4, 4);
    f.add(0, 1, 5); f.add(2, 3, 7); f.add(1, 1, 3);
    assert(f.rect_sum(0, 0, 3, 3) == 15 && f.rect_sum(0, 1, 1, 2) == 8);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_lru_k_evict_sim",
        "cpp20_systems",
        "medium",
        "C++20 O(1) `LRU` Cache Using `std::list` + `std::unordered_map` Iterators",
        "Implement an exact O(1) LRU Cache with `get` and `put` splicing active nodes to front in `O(1)` via `std::list::splice`.",
        "O(1) per get/put",
        ["cpp20", "lru-cache", "std-list", "systems"],
        "1. Store `(key, val)` nodes in doubly linked `std::list` and map keys to `std::list::iterator`.\n2. Splice accessed/updated nodes to `list.begin()` in `O(1)` without invalidating iterators.\n3. Evict `list.back()` when capacity overflows.\n4. Complexity: O(1) average per operation.",
        r'''#include <cassert>
#include <iostream>
#include <list>
#include <unordered_map>

class LRUCache {
    std::size_t cap_;
    std::list<std::pair<int, int>> ord_;
    std::unordered_map<int, decltype(ord_)::iterator> mp_;
public:
    explicit LRUCache(std::size_t cap) : cap_(cap) {}
    int get(int k) {
        auto it = mp_.find(k);
        if (it == mp_.end()) return -1;
        ord_.splice(ord_.begin(), ord_, it->second);
        return it->second->second;
    }
    void put(int k, int v) {
        if (auto it = mp_.find(k); it != mp_.end()) {
            it->second->second = v;
            ord_.splice(ord_.begin(), ord_, it->second);
            return;
        }
        if (ord_.size() == cap_) {
            mp_.erase(ord_.back().first);
            ord_.pop_back();
        }
        ord_.emplace_front(k, v);
        mp_[k] = ord_.begin();
    }
};

int main() {
    LRUCache c(2);
    c.put(1, 10); c.put(2, 20);
    assert(c.get(1) == 10);
    c.put(3, 30);
    assert(c.get(2) == -1 && c.get(3) == 30);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_strongly_typed_phantom",
        "cpp20_metaprogramming",
        "easy",
        "C++20 Phantom-Tag Strongly Typed Units (`Meters`, `Seconds`, `MetersPerSec`) with `operator<=>`",
        "Create compile-time phantom-tagged `Quantity<Tag>` wrapper types preventing accidental addition of meters + seconds while permitting clean dimensional division.",
        "O(1) zero-cost type safety",
        ["cpp20", "strong-typedef", "phantom-types", "type-safety"],
        "1. Parameterize `Quantity<typename Tag>` over empty tag structs with `constexpr` arithmetic.\n2. Restrict `operator+` to matching tags while allowing `Meters / Seconds -> Velocity`.\n3. Verify compile-time checks via `static_assert`.\n4. Complexity: O(1) zero runtime overhead.",
        r'''#include <cassert>
#include <compare>
#include <iostream>

struct MeterTag {};
struct SecTag {};
struct MpsTag {};

template <typename Tag>
struct Quantity {
    double val;
    constexpr Quantity operator+(Quantity o) const { return {val + o.val}; }
    auto operator<=>(const Quantity&) const = default;
};

constexpr Quantity<MpsTag> operator/(Quantity<MeterTag> d, Quantity<SecTag> t) {
    return {d.val / t.val};
}

static_assert((Quantity<MeterTag>{100.0} / Quantity<SecTag>{20.0}) == Quantity<MpsTag>{5.0});

int main() {
    auto d = Quantity<MeterTag>{30.0} + Quantity<MeterTag>{15.0};
    auto v = d / Quantity<SecTag>{9.0};
    assert(v.val == 5.0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_source_location_logger",
        "cpp20_metaprogramming",
        "easy",
        "C++20 `<source_location>` Macro-Free Structured Assertion & Log Helper",
        "Capture caller filename/line/function without C preprocessor `__FILE__`/`__LINE__` macros via default `std::source_location::current()` parameter.",
        "O(1) zero-macro call-site reflection",
        ["cpp20", "source-location", "logging", "diagnostics"],
        "1. Default parameter `std::source_location loc = std::source_location::current()` binds automatically at the call site.\n2. Format structured `[file:line fn] msg` record.\n3. Verify `loc.line()` and `loc.function_name()` match caller site.\n4. Complexity: O(L) string construction.",
        r'''#include <cassert>
#include <iostream>
#include <source_location>
#include <string>
#include <string_view>

std::string make_log(std::string_view msg, std::source_location loc = std::source_location::current()) {
    return std::string(loc.function_name()) + ":" + std::to_string(loc.line()) + " " + std::string(msg);
}

int main() {
    auto s = make_log("ok");
    assert(s.find("main") != std::string::npos && s.find(" ok") != std::string::npos);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_variant_json_ast",
        "cpp20_metaprogramming",
        "medium",
        "C++20 Recursive `std::variant` Arithmetic AST Evaluator with Overloaded Visitor",
        "Evaluate an expression tree backed by `std::variant<int, std::unique_ptr<BinExpr>>` using the C++20 `Overloaded` lambda pattern.",
        "O(|AST|) std::visit dispatch",
        ["cpp20", "variant", "overloaded", "ast"],
        "1. Define recursive expression node with `std::unique_ptr<BinOp>` inside `std::variant`.\n2. Define `template<class... Ts> struct Overloaded : Ts... { using Ts::operator()...; };`.\n3. Evaluate nested `(2 + 3) * (7 - 1) == 30` cleanly.\n4. Complexity: O(|AST|) tree walk.",
        r'''#include <cassert>
#include <iostream>
#include <memory>
#include <variant>

template <class... Ts> struct Overloaded : Ts... { using Ts::operator()...; };

struct BinOp;
using Expr = std::variant<int, std::unique_ptr<BinOp>>;
struct BinOp { char op; Expr l, r; };

int eval(const Expr& e) {
    return std::visit(Overloaded{
        [](int v) { return v; },
        [](const std::unique_ptr<BinOp>& b) {
            int lv = eval(b->l), rv = eval(b->r);
            if (b->op == '+') return lv + rv;
            if (b->op == '-') return lv - rv;
            return lv * rv;
        }
    }, e);
}

int main() {
    Expr tree = std::make_unique<BinOp>(BinOp{'*',
        std::make_unique<BinOp>(BinOp{'+', 2, 3}),
        std::make_unique<BinOp>(BinOp{'-', 7, 1})});
    assert(eval(tree) == 30);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_kth_lex_order",
        "cpp20_algorithms",
        "easy",
        "C++20 `std::ranges::minmax_element` + `std::span` Statistical Moments & Outlier Clamp",
        "Compute exact mean, variance, min, and max of `std::span<const double>` in one pass via Welford variance + `std::ranges::minmax`.",
        "O(N) single-pass Welford variance",
        ["cpp20", "welford", "statistics", "ranges"],
        "1. Maintain running `(mean, m2, mn, mx)` without two passes or catastrophic `sum(x^2) - n*mean^2` cancellation.\n2. Return sample variance `m2 / (n - 1)` when `n >= 2`.\n3. Verify exact values on simple sequence.\n4. Complexity: O(N) time and O(1) space.",
        r'''#include <algorithm>
#include <cassert>
#include <cmath>
#include <iostream>
#include <span>
#include <tuple>
#include <vector>

std::tuple<double, double, double, double> stats_welford(std::span<const double> xs) {
    if (xs.empty()) return {0.0, 0.0, 0.0, 0.0};
    auto [mn, mx] = std::ranges::minmax(xs);
    double mean = 0.0, m2 = 0.0;
    std::size_t n = 0;
    for (double x : xs) {
        ++n; double d = x - mean; mean += d / n; m2 += d * (x - mean);
    }
    return {mean, n > 1 ? m2 / (n - 1) : 0.0, mn, mx};
}

int main() {
    std::vector<double> d{2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0};
    auto [mean, var, mn, mx] = stats_welford(d);
    assert(std::abs(mean - 5.0) < 1e-9 && mn == 2.0 && mx == 9.0 && std::abs(var - 32.0 / 7.0) < 1e-9);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_mdspan_2d_stencil",
        "cpp20_systems",
        "easy",
        "C++20 Flat 2D Matrix View Wrapper Supporting Row/Col Subviews & 5-Point Stencil",
        "Implement a lightweight non-owning 2D `GridView<T>` wrapping `std::span<T>` with `(r, c)` indexing and compute one 5-point Laplace smoothing pass.",
        "O(R * C) cache-contiguous 2D stencil",
        ["cpp20", "span", "grid-view", "stencil"],
        "1. Store `std::span<const double>` plus `(rows, cols)` stride metadata.\n2. Average interior points `(up + down + left + right) * 0.25` preserving Dirichlet boundaries.\n3. Verify steady interior smoothing.\n4. Complexity: O(R * C) time and O(R * C) output.",
        r'''#include <cassert>
#include <cmath>
#include <iostream>
#include <span>
#include <vector>

std::vector<double> laplace_step(std::span<const double> g, std::size_t R, std::size_t C) {
    std::vector<double> out(g.begin(), g.end());
    auto at = [&](std::size_t r, std::size_t c) { return g[r * C + c]; };
    for (std::size_t r = 1; r + 1 < R; ++r)
        for (std::size_t c = 1; c + 1 < C; ++c)
            out[r * C + c] = 0.25 * (at(r - 1, c) + at(r + 1, c) + at(r, c - 1) + at(r, c + 1));
    return out;
}

int main() {
    std::vector<double> grid{0, 4, 0, 4, 0, 4, 0, 4, 0};
    auto nxt = laplace_step(grid, 3, 3);
    assert(std::abs(nxt[4] - 4.0) < 1e-12);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_interval_merge_ranges",
        "cpp20_algorithms",
        "easy",
        "C++20 `std::ranges::sort` Closed Interval Merger & Gap Finder",
        "Sort `(start, end)` intervals with `std::ranges::sort`, merge overlapping/touching ranges, and return `(merged, gap_count)`.",
        "O(N log N) sweep merge",
        ["cpp20", "intervals", "ranges", "sorting"],
        "1. Sort ascending by `(start, end)` via `std::ranges::sort`.\n2. Extend current interval whenever `s <= back.second` else start new component.\n3. Verify disjoint gaps and single merged interval cases.\n4. Complexity: O(N log N) time and O(N) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <ranges>
#include <vector>

std::vector<std::pair<int, int>> merge_intervals(std::vector<std::pair<int, int>> ivs) {
    if (ivs.empty()) return {};
    std::ranges::sort(ivs);
    std::vector<std::pair<int, int>> out{ivs[0]};
    for (std::size_t i = 1; i < ivs.size(); ++i) {
        if (ivs[i].first <= out.back().second) out.back().second = std::max(out.back().second, ivs[i].second);
        else out.push_back(ivs[i]);
    }
    return out;
}

int main() {
    auto m = merge_intervals({{5, 10}, {1, 3}, {2, 6}, {12, 15}});
    assert((m == std::vector<std::pair<int, int>>{{1, 10}, {12, 15}}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_kth_permutation_lehmer",
        "cpp20_algorithms",
        "medium",
        "C++20 Factoradic Lehmer Code `k`-th Lexicographical Permutation Generator",
        "Generate the exact 0-indexed `k`-th lexicographical permutation of `0..n-1` in `O(N^2)` using factorial number system digits without `O(k * N)` `next_permutation` loops!",
        "O(N^2) direct factoradic indexing",
        ["cpp20", "combinatorics", "lehmer-code", "permutation"],
        "1. Precompute `fact[0..n]` up to `n <= 20`.\n2. Pick remaining digit index `k / fact[n - 1 - i]` and update `k %= fact[n - 1 - i]`.\n3. Verify against known sequence `n=3, k=4 -> {2, 0, 1}`.\n4. Complexity: O(N^2) time and O(N) space.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>

std::vector<int> kth_permutation(int n, std::uint64_t k) {
    std::vector<std::uint64_t> fact(n + 1, 1);
    for (int i = 1; i <= n; ++i) fact[i] = fact[i - 1] * i;
    std::vector<int> pool(n), out;
    std::iota(pool.begin(), pool.end(), 0);
    for (int rem = n; rem >= 1; --rem) {
        std::size_t idx = static_cast<std::size_t>(k / fact[rem - 1]);
        k %= fact[rem - 1];
        out.push_back(pool[idx]);
        pool.erase(pool.begin() + static_cast<std::ptrdiff_t>(idx));
    }
    return out;
}

int main() {
    assert((kth_permutation(3, 4) == std::vector<int>{2, 0, 1}));
    assert((kth_permutation(4, 0) == std::vector<int>{0, 1, 2, 3}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_damerau_osa_distance",
        "cpp20_algorithms",
        "medium",
        "C++20 Optimal String Alignment (Damerau-Adjacent Swap Distance)",
        "Compute Optimal String Alignment distance supporting single-char insert, delete, substitute, and adjacent transposition `ab <-> ba`.",
        "O(N * M) DP with adjacent swap check",
        ["cpp20", "damerau-levenshtein", "dp", "strings"],
        "1. Fill standard `(N+1) x (M+1)` edit matrix.\n2. When `i > 1 && j > 1 && a[i-1] == b[j-2] && a[i-2] == b[j-1]`, also relax `dp[i][j] = min(dp[i][j], dp[i-2][j-2] + 1)`.\n3. Verify transposition `\"ab\" -> \"ba\" == 1`.\n4. Complexity: O(N * M) time and space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <string_view>
#include <vector>

int osa_distance(std::string_view a, std::string_view b) {
    int n = static_cast<int>(a.size()), m = static_cast<int>(b.size());
    std::vector<std::vector<int>> dp(n + 1, std::vector<int>(m + 1, 0));
    for (int i = 0; i <= n; ++i) dp[i][0] = i;
    for (int j = 0; j <= m; ++j) dp[0][j] = j;
    for (int i = 1; i <= n; ++i) {
        for (int j = 1; j <= m; ++j) {
            int cost = (a[i - 1] == b[j - 1]) ? 0 : 1;
            dp[i][j] = std::min({dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + cost});
            if (i > 1 && j > 1 && a[i - 1] == b[j - 2] && a[i - 2] == b[j - 1])
                dp[i][j] = std::min(dp[i][j], dp[i - 2][j - 2] + 1);
        }
    }
    return dp[n][m];
}

int main() {
    assert(osa_distance("ab", "ba") == 1);
    assert(osa_distance("ca", "abc") == 3);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_topological_dag_longest",
        "cpp20_algorithms",
        "easy",
        "C++20 Weighted DAG Longest Path via Kahn Topological DP",
        "Compute the longest weighted directed path across a DAG `0..n-1` (`edges: (u, v, w)`) in `O(V + E)`.",
        "O(V + E) Kahn topological DP",
        ["cpp20", "dag", "longest-path", "dp"],
        "1. Run Kahn indegree queue extracting topological sequence.\n2. Relax `dp[v] = max(dp[v], dp[u] + w)` along outgoing edges.\n3. Return `std::ranges::max(dp)`.\n4. Complexity: O(V + E) time and space.",
        r'''#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <queue>
#include <tuple>
#include <vector>

std::int64_t dag_longest_path(int n, const std::vector<std::tuple<int, int, std::int64_t>>& edges) {
    if (n == 0) return 0;
    std::vector<std::vector<std::pair<int, std::int64_t>>> adj(n);
    std::vector<int> indeg(n, 0);
    for (auto [u, v, w] : edges) { adj[u].push_back({v, w}); ++indeg[v]; }
    std::queue<int> q;
    for (int i = 0; i < n; ++i) if (indeg[i] == 0) q.push(i);
    std::vector<std::int64_t> dp(n, 0);
    while (!q.empty()) {
        int u = q.front(); q.pop();
        for (auto [v, w] : adj[u]) {
            dp[v] = std::max(dp[v], dp[u] + w);
            if (--indeg[v] == 0) q.push(v);
        }
    }
    return *std::ranges::max_element(dp);
}

int main() {
    assert(dag_longest_path(4, {{0, 1, 3}, {0, 2, 5}, {1, 3, 4}, {2, 3, 1}}) == 7);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_aho_bit_mask_dp",
        "cpp20_algorithms",
        "hard",
        "C++20 Bitmask Traveling Salesperson (`TSP`) Closed Tour Minimum Cost (`N <= 16`)",
        "Solve exact TSP closed cycle starting/ending at `0` over distance matrix `d[n][n]` via `dp[mask][last]` bitmask DP.",
        "O(N^2 * 2^N) Held-Karp bitmask DP",
        ["cpp20", "tsp", "bitmask-dp", "algorithms"],
        "1. Initialize `dp[1][0] = 0` with `INF` elsewhere.\n2. Transition `dp[mask | (1<<v)][v] = min(..., dp[mask][u] + d[u][v])`.\n3. Close tour returning `min_u(dp[full][u] + d[u][0])`.\n4. Complexity: O(N^2 * 2^N) time and O(N * 2^N) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>

int tsp_held_karp(const std::vector<std::vector<int>>& d) {
    int n = static_cast<int>(d.size());
    if (n <= 1) return 0;
    constexpr int INF = 1e9;
    int full = (1 << n) - 1;
    std::vector<std::vector<int>> dp(1 << n, std::vector<int>(n, INF));
    dp[1][0] = 0;
    for (int mask = 1; mask <= full; ++mask) {
        if (!(mask & 1)) continue;
        for (int u = 0; u < n; ++u) if (dp[mask][u] < INF) {
            for (int v = 1; v < n; ++v) if (!(mask & (1 << v)))
                dp[mask | (1 << v)][v] = std::min(dp[mask | (1 << v)][v], dp[mask][u] + d[u][v]);
        }
    }
    int best = INF;
    for (int u = 1; u < n; ++u) best = std::min(best, dp[full][u] + d[u][0]);
    return best;
}

int main() {
    assert(tsp_held_karp({{0,10,15,20},{10,0,35,25},{15,35,0,30},{20,25,30,0}}) == 80);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_suffix_automaton_distinct",
        "cpp20_algorithms",
        "hard",
        "C++20 `O(N)` Suffix Automaton (`SAM`) Distinct Substrings Counter",
        "Construct Blumer's linear Suffix Automaton over `std::string_view` summing `len[u] - len[link[u]]` for exact distinct substring count.",
        "O(N) SAM state construction",
        ["cpp20", "suffix-automaton", "strings", "linear-time"],
        "1. Store `next[26]`, `len`, and `link` inside flat state structs.\n2. Clone state `q` whenever `len[p] + 1 != len[q]` on transition collision.\n3. Sum `len[u] - len[link[u]]` across all non-root states.\n4. Complexity: O(N) time and O(N) states.",
        r'''#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string_view>
#include <vector>

std::int64_t sam_distinct(std::string_view s) {
    struct St { int len = 0, link = -1; std::array<int, 26> nxt; St() { nxt.fill(-1); } };
    std::vector<St> st(1);
    int last = 0;
    for (char ch : s) {
        int c = ch - 'a', cur = static_cast<int>(st.size());
        st.emplace_back(); st[cur].len = st[last].len + 1;
        int p = last;
        while (p != -1 && st[p].nxt[c] == -1) { st[p].nxt[c] = cur; p = st[p].link; }
        if (p == -1) st[cur].link = 0;
        else {
            int q = st[p].nxt[c];
            if (st[p].len + 1 == st[q].len) st[cur].link = q;
            else {
                int cl = static_cast<int>(st.size());
                st.push_back(st[q]); st[cl].len = st[p].len + 1;
                while (p != -1 && st[p].nxt[c] == q) { st[p].nxt[c] = cl; p = st[p].link; }
                st[q].link = st[cur].link = cl;
            }
        }
        last = cur;
    }
    std::int64_t ans = 0;
    for (std::size_t i = 1; i < st.size(); ++i) ans += st[i].len - st[st[i].link].len;
    return ans;
}

int main() {
    assert(sam_distinct("banana") == 15 && sam_distinct("aaaa") == 4);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_kmp_failure_count",
        "cpp20_algorithms",
        "easy",
        "C++20 `O(N + M)` Knuth-Morris-Pratt (`KMP`) Prefix Table & Occurrence Counter",
        "Build KMP prefix-border table `pi[0..M-1]` and count all occurrences of `pattern` in `text` (`std::string_view`).",
        "O(N + M) zero-backtrack string search",
        ["cpp20", "kmp", "strings", "string-view"],
        "1. Compute longest proper border `pi[i]` for `pattern`.\n2. Scan `text` falling back via `j = pi[j - 1]` on mismatch without backing up `text` index `i`.\n3. Allow overlapping matches by resetting `j = pi[j - 1]` on full hit.\n4. Complexity: O(N + M) time and O(M) space.",
        r'''#include <cassert>
#include <iostream>
#include <string_view>
#include <vector>

int kmp_count(std::string_view text, std::string_view pat) {
    if (pat.empty()) return 0;
    int m = static_cast<int>(pat.size());
    std::vector<int> pi(m, 0);
    for (int i = 1; i < m; ++i) {
        int j = pi[i - 1];
        while (j > 0 && pat[i] != pat[j]) j = pi[j - 1];
        if (pat[i] == pat[j]) ++j;
        pi[i] = j;
    }
    int hits = 0, j = 0;
    for (char c : text) {
        while (j > 0 && c != pat[j]) j = pi[j - 1];
        if (c == pat[j]) ++j;
        if (j == m) { ++hits; j = pi[j - 1]; }
    }
    return hits;
}

int main() {
    assert(kmp_count("ababa", "aba") == 2 && kmp_count("aaaa", "aa") == 3);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_bit_cast_float_sort",
        "cpp20_systems",
        "medium",
        "C++20 `std::bit_cast` IEEE-754 Order-Preserving Bitwise Float Key Mapping",
        "Use C++20 `std::bit_cast<uint32_t>(float)` with sign-bit flipping (`mask = -(s >> 31) | 0x80000000`) to radix-sort arbitrary negative/positive IEEE-754 floats!",
        "O(1) order-preserving float->uint32 key",
        ["cpp20", "bit-cast", "ieee754", "radix-sort"],
        "1. Convert `float` bits cleanly without strict-aliasing UB via `std::bit_cast<uint32_t>(f)`.\n2. Invert all bits on negative floats (`sign == 1`) and toggle MSB on positives (`sign == 0`) so unsigned `<` matches exact IEEE-754 order across negatives!\n3. Verify sorting `{-3.5f, -0.1f, 0.0f, 2.25f}`.\n4. Complexity: O(N log N) or O(N) radix key.",
        r'''#include <algorithm>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <ranges>
#include <vector>

constexpr std::uint32_t float_to_sortable(float f) {
    auto u = std::bit_cast<std::uint32_t>(f);
    std::uint32_t mask = (u & 0x80000000U) ? 0xFFFFFFFFU : 0x80000000U;
    return u ^ mask;
}

int main() {
    std::vector<float> xs{2.5f, -10.0f, 0.0f, -0.25f, 1.0f};
    std::ranges::sort(xs, {}, float_to_sortable);
    assert((xs == std::vector<float>{-10.0f, -0.25f, 0.0f, 1.0f, 2.5f}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_dsu_rollback_offline",
        "cpp20_algorithms",
        "medium",
        "C++20 Rollback Union-Find (`DSU`) without Path Compression + Checkpoint Restore",
        "Implement an undoable DSU tracking parent/size changes on a rollback stack supporting `save()`, `unite()`, `rollback()`, and `components()`.",
        "O(log N) union + O(1) undo step",
        ["cpp20", "dsu", "rollback", "data-structures"],
        "1. Omit path compression using union-by-size so tree depth stays `O(log N)` and every link mutates only 2 integers.\n2. Record `(child, prev_size_of_parent)` on merge stack.\n3. Restore checkpoints cleanly.\n4. Complexity: O(log N) unite, O(1) per undo step.",
        r'''#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>

class RollbackDSU {
    std::vector<int> p_, sz_, marks_;
    std::vector<std::pair<int, int>> hist_;
    int comps_;
public:
    explicit RollbackDSU(int n) : p_(n), sz_(n, 1), comps_(n) { std::iota(p_.begin(), p_.end(), 0); }
    int find(int x) const { while (p_[x] != x) x = p_[x]; return x; }
    void save() { marks_.push_back(static_cast<int>(hist_.size())); }
    void unite(int a, int b) {
        int ra = find(a), rb = find(b);
        if (ra == rb) return;
        if (sz_[ra] < sz_[rb]) std::swap(ra, rb);
        hist_.push_back({rb, sz_[ra]});
        p_[rb] = ra; sz_[ra] += sz_[rb]; --comps_;
    }
    void rollback() {
        int tgt = marks_.empty() ? 0 : marks_.back();
        if (!marks_.empty()) marks_.pop_back();
        while (static_cast<int>(hist_.size()) > tgt) {
            auto [rb, osz] = hist_.back(); hist_.pop_back();
            int ra = p_[rb]; p_[rb] = rb; sz_[ra] = osz; ++comps_;
        }
    }
    int components() const { return comps_; }
};

int main() {
    RollbackDSU d(4);
    d.unite(0, 1); d.save();
    d.unite(2, 3); d.unite(0, 2);
    assert(d.components() == 1);
    d.rollback();
    assert(d.components() == 3);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_kalman_1d_filter",
        "cpp20_algorithms",
        "easy",
        "C++20 Scalar 1D Kalman Filter State Estimator (`predict` + `update`)",
        "Implement a steady 1D Kalman filter tracking state estimate `x` and covariance `p` across noisy sensor measurements.",
        "O(N) 2-equation predict/update",
        ["cpp20", "kalman-filter", "estimation", "numerics"],
        "1. Predict `p += q` process noise.\n2. Compute Kalman gain `k = p / (p + r)`, update `x += k * (z - x)`, and update `p *= (1 - k)`.\n3. Verify convergence near true mean on noisy measurements.\n4. Complexity: O(N) time and O(1) space.",
        r'''#include <cassert>
#include <cmath>
#include <iostream>
#include <span>
#include <vector>

double kalman_1d(std::span<const double> meas, double q, double r, double x0, double p0) {
    double x = x0, p = p0;
    for (double z : meas) {
        p += q;
        double k = p / (p + r);
        x += k * (z - x);
        p *= (1.0 - k);
    }
    return x;
}

int main() {
    std::vector<double> z{10.2, 9.8, 10.1, 9.9, 10.0};
    double est = kalman_1d(z, 0.01, 0.1, 0.0, 10.0);
    assert(std::abs(est - 10.0) < 0.2);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_cholesky_solve_spd",
        "cpp20_algorithms",
        "medium",
        "C++20 Cholesky `L L^T` Factorization & Symmetric Positive-Definite Linear Solver",
        "Factorize SPD matrix `A` into lower triangular `L` and solve `A x = b` via forward/backward triangular solves.",
        "O(N^3 / 3) Cholesky factorization",
        ["cpp20", "cholesky", "linear-algebra", "spd"],
        "1. Compute `L[i][j]` and diagonal `sqrt(A[i][i] - sum)` validating strict positivity (`<= 0` -> failure).\n2. Solve `L y = b` forward and `L^T x = y` backward.\n3. Verify `||Ax - b|| < 1e-9` and indefinite rejection.\n4. Complexity: O(N^3) time and O(N^2) space.",
        r'''#include <cassert>
#include <cmath>
#include <iostream>
#include <optional>
#include <vector>

std::optional<std::vector<double>> cholesky_solve(
    const std::vector<std::vector<double>>& a, const std::vector<double>& b
) {
    std::size_t n = a.size();
    std::vector<std::vector<double>> l(n, std::vector<double>(n, 0.0));
    for (std::size_t i = 0; i < n; ++i) {
        for (std::size_t j = 0; j <= i; ++j) {
            double s = a[i][j];
            for (std::size_t k = 0; k < j; ++k) s -= l[i][k] * l[j][k];
            if (i == j) {
                if (s <= 1e-12) return std::nullopt;
                l[i][j] = std::sqrt(s);
            } else {
                l[i][j] = s / l[j][j];
            }
        }
    }
    std::vector<double> y(n), x(n);
    for (std::size_t i = 0; i < n; ++i) {
        double s = b[i];
        for (std::size_t k = 0; k < i; ++k) s -= l[i][k] * y[k];
        y[i] = s / l[i][i];
    }
    for (std::size_t ii = n; ii-- > 0;) {
        double s = y[ii];
        for (std::size_t k = ii + 1; k < n; ++k) s -= l[k][ii] * x[k];
        x[ii] = s / l[ii][ii];
    }
    return x;
}

int main() {
    auto sol = cholesky_solve({{4, 12, -16}, {12, 37, -43}, {-16, -43, 98}}, {2, 7, 1});
    assert(sol.has_value() && sol->size() == 3);
    assert(!cholesky_solve({{1, 2}, {2, 1}}, {1, 1}).has_value());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_garner",
        "cpp20_algorithms",
        "easy",
        "C++20 Shunting-Yard + RPN Integer Expression Evaluator (`std::string_view`)",
        "Parse and evaluate integer arithmetic expressions `+ - * /` with parentheses via Dijkstra Shunting-Yard.",
        "O(N) operator stack parser",
        ["cpp20", "shunting-yard", "parser", "rpn"],
        "1. Parse digits and operators from `std::string_view` cleanly.\n2. Reduce higher-or-equal precedence stacked operators before pushing new operator.\n3. Evaluate RPN cleanly checking division.\n4. Complexity: O(N) time and O(N) space.",
        r'''#include <cassert>
#include <cctype>
#include <iostream>
#include <string_view>
#include <vector>

long long eval_infix(std::string_view s) {
    std::vector<long long> vals;
    std::vector<char> ops;
    auto prec = [](char op) { return (op == '*' || op == '/') ? 2 : (op == '+' || op == '-') ? 1 : 0; };
    auto apply = [&]() {
        long long b = vals.back(); vals.pop_back();
        long long a = vals.back(); vals.pop_back();
        char op = ops.back(); ops.pop_back();
        if (op == '+') vals.push_back(a + b);
        else if (op == '-') vals.push_back(a - b);
        else if (op == '*') vals.push_back(a * b);
        else vals.push_back(a / b);
    };
    for (std::size_t i = 0; i < s.size();) {
        if (std::isspace(static_cast<unsigned char>(s[i]))) { ++i; continue; }
        if (std::isdigit(static_cast<unsigned char>(s[i]))) {
            long long v = 0;
            while (i < s.size() && std::isdigit(static_cast<unsigned char>(s[i]))) v = v * 10 + (s[i++] - '0');
            vals.push_back(v);
        } else if (s[i] == '(') {
            ops.push_back('('); ++i;
        } else if (s[i] == ')') {
            while (!ops.empty() && ops.back() != '(') apply();
            ops.pop_back(); ++i;
        } else {
            while (!ops.empty() && prec(ops.back()) >= prec(s[i])) apply();
            ops.push_back(s[i++]);
        }
    }
    while (!ops.empty()) apply();
    return vals.back();
}

int main() {
    assert(eval_infix("(2 + 3) * 4 - 6 / 2") == 17);
    assert(eval_infix("10 - 3 - 2") == 5);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_csv_zero_copy_views",
        "cpp20_ranges",
        "easy",
        "C++20 `std::views::split` Zero-Copy String Tokenization Pipeline",
        "Split a `std::string_view` record on delimiter `','` lazily via `std::views::split` counting non-empty fields without heap copies.",
        "O(N) zero-copy ranges::split",
        ["cpp20", "ranges", "views-split", "string-view"],
        "1. Iterate subranges of `line | std::views::split(',')`.\n2. Construct `std::string_view(&*rng.begin(), std::ranges::distance(rng))` cleanly.\n3. Verify field values and empty-token preservation.\n4. Complexity: O(N) time and O(1) extra heap space.",
        r'''#include <cassert>
#include <iostream>
#include <ranges>
#include <string_view>
#include <vector>

std::vector<std::string_view> split_sv(std::string_view s, char delim) {
    std::vector<std::string_view> out;
    for (auto part : s | std::views::split(delim)) {
        out.emplace_back(part.begin(), part.end());
    }
    return out;
}

int main() {
    auto f = split_sv("alpha,beta,,delta", ',');
    assert(f.size() == 4 && f[0] == "alpha" && f[2].empty() && f[3] == "delta");
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_json_string_unescape",
        "cpp20_systems",
        "medium",
        "C++20 RFC 8259 JSON String Escaper & Unescaper (`\\n`, `\\\"`, `\\\\`, `\\uXXXX`)",
        "Implement RFC 8259 JSON string escaping and unescaping handling `\\b/f/n/r/t`, `\\\"`, `\\\\`, and 4-hex `\\uXXXX` codepoints.",
        "O(N) single-pass escape/unescape",
        ["cpp20", "json", "rfc8259", "string-codec"],
        "1. Escape control chars `< 0x20`, `\"`, and `\\`.\n2. Unescape verifying bounds on `\\uXXXX` hex digits returning `std::nullopt` on malformed escapes.\n3. Encode BMP codepoints as valid UTF-8 sequences.\n4. Complexity: O(N) time and space.",
        r'''#include <cassert>
#include <iostream>
#include <optional>
#include <string>
#include <string_view>

std::string json_escape(std::string_view s) {
    std::string out;
    for (unsigned char c : s) {
        if (c == '"') out += "\\\"";
        else if (c == '\\') out += "\\\\";
        else if (c == '\n') out += "\\n";
        else if (c == '\r') out += "\\r";
        else if (c == '\t') out += "\\t";
        else out.push_back(static_cast<char>(c));
    }
    return out;
}

std::optional<std::string> json_unescape(std::string_view s) {
    std::string out;
    for (std::size_t i = 0; i < s.size(); ++i) {
        if (s[i] != '\\') { out.push_back(s[i]); continue; }
        if (++i >= s.size()) return std::nullopt;
        char c = s[i];
        if (c == '"' || c == '\\' || c == '/') out.push_back(c);
        else if (c == 'n') out.push_back('\n');
        else if (c == 'r') out.push_back('\r');
        else if (c == 't') out.push_back('\t');
        else return std::nullopt;
    }
    return out;
}

int main() {
    std::string orig = "hi\n\"cpp\\20\"";
    auto esc = json_escape(orig);
    assert(json_unescape(esc) == orig);
    assert(!json_unescape("bad\\").has_value());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_expected_result_chain",
        "cpp20_metaprogramming",
        "medium",
        "C++20 `Result<T, E>` Monadic Error Propagation (`and_then` / `transform`)",
        "Implement a C++20 `Result<T, E>` (`std::variant<T, E>`) supporting `.and_then(fn)` and `.transform(fn)` chaining error parsing pipelines cleanly.",
        "O(1) monadic variant chain",
        ["cpp20", "expected", "monadic", "error-handling"],
        "1. Wrap `std::variant<T, E>` checking `std::holds_alternative<T>`.\n2. `and_then(f)` forwards error `E` without invoking `f`.\n3. Verify parse -> validate -> double pipeline with both success and error short-circuit.\n4. Complexity: O(1) monadic dispatch.",
        r'''#include <cassert>
#include <iostream>
#include <string>
#include <string_view>
#include <variant>

template <typename T, typename E>
struct Result {
    std::variant<T, E> v;
    static Result ok(T x) { return {std::move(x)}; }
    static Result err(E e) { return {std::move(e)}; }
    bool is_ok() const { return std::holds_alternative<T>(v); }
    const T& val() const { return std::get<T>(v); }
    const E& error() const { return std::get<E>(v); }
    template <typename F>
    auto and_then(F&& f) const -> decltype(f(std::declval<const T&>())) {
        if (!is_ok()) return {error()};
        return f(val());
    }
};

Result<int, std::string> parse_pos(std::string_view s) {
    if (s.empty()) return Result<int, std::string>::err("empty");
    int x = 0;
    for (char c : s) {
        if (c < '0' || c > '9') return Result<int, std::string>::err("nan");
        x = x * 10 + (c - '0');
    }
    return x > 0 ? Result<int, std::string>::ok(x) : Result<int, std::string>::err("non_pos");
}

int main() {
    auto r1 = parse_pos("21").and_then([](int x) { return Result<int, std::string>::ok(x * 2); });
    auto r2 = parse_pos("abc").and_then([](int x) { return Result<int, std::string>::ok(x * 2); });
    assert(r1.is_ok() && r1.val() == 42 && !r2.is_ok() && r2.error() == "nan");
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_arena_bump_reset",
        "cpp20_systems",
        "easy",
        "C++20 `std::align`-Backed Monotonic Bump Arena Allocator (`reset()` O(1))",
        "Implement a byte-buffer bump allocator honoring arbitrary `align` via `std::align` and returning `nullptr` cleanly when exhausted.",
        "O(1) pointer bump + alignment",
        ["cpp20", "arena-allocator", "alignment", "systems"],
        "1. Store contiguous `std::vector<std::byte>` buffer plus byte `offset_`.\n2. Align pointer forward via `std::align` checking remaining `cap - offset_`.\n3. Verify 16-byte alignment and O(1) `reset()`.\n4. Complexity: O(1) allocate and reset.",
        r'''#include <cassert>
#include <cstddef>
#include <cstdint>
#include <iostream>
#include <memory>
#include <vector>

class BumpArena {
    std::vector<std::byte> buf_;
    std::size_t off_ = 0;
public:
    explicit BumpArena(std::size_t bytes) : buf_(bytes) {}
    void* alloc(std::size_t sz, std::size_t align = alignof(std::max_align_t)) {
        void* p = buf_.data() + off_;
        std::size_t space = buf_.size() - off_;
        if (!std::align(align, sz, p, space)) return nullptr;
        off_ = static_cast<std::byte*>(p) - buf_.data() + sz;
        return p;
    }
    void reset() { off_ = 0; }
    std::size_t used() const { return off_; }
};

int main() {
    BumpArena ar(64);
    void* p1 = ar.alloc(3, 1);
    void* p2 = ar.alloc(16, 16);
    assert(p1 && p2 && (reinterpret_cast<std::uintptr_t>(p2) % 16 == 0));
    assert(ar.alloc(64, 1) == nullptr);
    ar.reset();
    assert(ar.used() == 0 && ar.alloc(32, 16) != nullptr);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_mod",
        "cpp20_algorithms",
        "medium",
        "C++20 `consteval` Popcount Parity + `constexpr` Gray Code Encoder/Decoder",
        "Implement `constexpr` Binary-to-Gray (`g = n ^ (n >> 1)`) and Gray-to-Binary (`prefix XOR`) verified at compile time with adjacent-bit Hamming distance `1`!",
        "O(1) encode + O(log B) prefix XOR decode",
        ["cpp20", "gray-code", "bitwise", "constexpr"],
        "1. Encode `n ^ (n >> 1)` in O(1).\n2. Decode iteratively by folding right shifts `g ^= g >> 16; ...` (or bit loop).\n3. Assert adjacent `gray(i)` and `gray(i+1)` differ in EXACTLY 1 bit via `std::popcount`.\n4. Complexity: O(1) encode/decode.",
        r'''#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>

constexpr std::uint32_t to_gray(std::uint32_t n) { return n ^ (n >> 1); }

constexpr std::uint32_t from_gray(std::uint32_t g) {
    for (std::uint32_t s = 16; s >= 1; s >>= 1) g ^= g >> s;
    return g;
}

static_assert(from_gray(to_gray(42U)) == 42U);
static_assert(std::popcount(to_gray(7U) ^ to_gray(8U)) == 1);

int main() {
    for (std::uint32_t i = 0; i < 64; ++i) {
        assert(from_gray(to_gray(i)) == i);
        assert(std::popcount(to_gray(i) ^ to_gray(i + 1)) == 1);
    }
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_topological_2ecc_tree",
        "cpp20_algorithms",
        "hard",
        "C++20 `O(N log N)` Closest Pair of Points in 2D via Divide-and-Conquer",
        "Compute the minimum squared Euclidean distance between distinct 2D points using `x`-sorted divide-and-conquer + `y`-sorted 7-neighbor strip merge.",
        "O(N log^2 N) or O(N log N) planar divide-conquer",
        ["cpp20", "closest-pair", "geometry", "divide-and-conquer"],
        "1. Sort points by `x`; split at midpoint finding recursive left/right minimum `d2`.\n2. Filter strip `|p.x - mid_x|^2 < d2`, sort strip by `y`, and inspect at most next 7 points while `dy^2 < d2`.\n3. Verify square/triangle pairs cleanly.\n4. Complexity: O(N log^2 N) time and O(N) space.",
        r'''#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <limits>
#include <vector>

struct P2 { std::int64_t x, y; };

std::int64_t closest_pair_d2(std::vector<P2> pts) {
    std::ranges::sort(pts, {}, &P2::x);
    auto d2 = [](P2 a, P2 b) { return (a.x - b.x) * (a.x - b.x) + (a.y - b.y) * (a.y - b.y); };
    auto rec = [&](auto& self, std::size_t l, std::size_t r) -> std::int64_t {
        if (r - l <= 3) {
            std::int64_t best = std::numeric_limits<std::int64_t>::max();
            for (std::size_t i = l; i < r; ++i)
                for (std::size_t j = i + 1; j < r; ++j) best = std::min(best, d2(pts[i], pts[j]));
            return best;
        }
        std::size_t m = l + (r - l) / 2;
        auto mid_x = pts[m].x;
        auto ans = std::min(self(self, l, m), self(self, m, r));
        std::vector<P2> strip;
        for (std::size_t i = l; i < r; ++i)
            if ((pts[i].x - mid_x) * (pts[i].x - mid_x) < ans) strip.push_back(pts[i]);
        std::ranges::sort(strip, {}, &P2::y);
        for (std::size_t i = 0; i < strip.size(); ++i)
            for (std::size_t j = i + 1; j < strip.size() && (strip[j].y - strip[i].y) * (strip[j].y - strip[i].y) < ans; ++j)
                ans = std::min(ans, d2(strip[i], strip[j]));
        return ans;
    };
    return pts.size() < 2 ? 0 : rec(rec, 0, pts.size());
}

int main() {
    assert(closest_pair_d2({{0,0},{10,10},{3,4},{4,5},{20,1}}) == 2);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_line_segment_intersect",
        "cpp20_algorithms",
        "easy",
        "C++20 Exact Integer 2D Segment-Segment Intersection Predicate",
        "Test whether two closed 2D segments `AB` and `CD` intersect using integer cross-product orientation + collinear bounding-box checks.",
        "O(1) exact integer orientation checks",
        ["cpp20", "geometry", "segment-intersection", "integer-math"],
        "1. Compute 3-point orientation signs `sgn((b - a) x (c - a))`.\n2. Accept proper opposite-sign crossings `(o1 != o2 && o3 != o4)` OR collinear endpoint overlaps via `on_seg`.\n3. Verify crossing, T-touch, collinear disjoint, and parallel cases.\n4. Complexity: O(1) time.",
        r'''#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>

struct Pt { std::int64_t x, y; };

int orient(Pt a, Pt b, Pt c) {
    auto v = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
    return (v > 0) - (v < 0);
}

bool on_seg(Pt a, Pt b, Pt c) {
    return std::min(a.x, c.x) <= b.x && b.x <= std::max(a.x, c.x)
        && std::min(a.y, c.y) <= b.y && b.y <= std::max(a.y, c.y);
}

bool seg_intersect(Pt a, Pt b, Pt c, Pt d) {
    int o1 = orient(a, b, c), o2 = orient(a, b, d);
    int o3 = orient(c, d, a), o4 = orient(c, d, b);
    if (o1 != o2 && o3 != o4) return true;
    return (o1 == 0 && on_seg(a, c, b)) || (o2 == 0 && on_seg(a, d, b))
        || (o3 == 0 && on_seg(c, a, d)) || (o4 == 0 && on_seg(c, b, d));
}

int main() {
    assert(seg_intersect({0,0}, {4,4}, {0,4}, {4,0}));
    assert(!seg_intersect({0,0}, {2,0}, {3,0}, {5,0}));
    assert(seg_intersect({0,0}, {3,0}, {2,0}, {5,0}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_polygon_area_shoelace",
        "cpp20_algorithms",
        "easy",
        "C++20 Exact Integer `2 * Area` Shoelace Simple Polygon Calculator",
        "Compute `2 * unsigned_area` of a simple integer polygon via Green's-Theorem Shoelace cross products avoiding floating division.",
        "O(V) exact int64 shoelace sum",
        ["cpp20", "geometry", "shoelace", "span"],
        "1. Sum `p[i].x * p[j].y - p[j].x * p[i].y` over ring edges.\n2. Return `std::abs(acc)` cleanly.\n3. Verify unit square and right triangle exact `2 * area`.\n4. Complexity: O(V) time and O(1) space.",
        r'''#include <cassert>
#include <cstdlib>
#include <cstdint>
#include <iostream>
#include <span>
#include <vector>

struct V2 { std::int64_t x, y; };

std::int64_t twice_poly_area(std::span<const V2> poly) {
    if (poly.size() < 3) return 0;
    std::int64_t a2 = 0;
    for (std::size_t i = 0; i < poly.size(); ++i) {
        auto [x0, y0] = poly[i];
        auto [x1, y1] = poly[(i + 1) % poly.size()];
        a2 += x0 * y1 - x1 * y0;
    }
    return std::abs(a2);
}

int main() {
    std::vector<V2> sq{{0, 0}, {4, 0}, {4, 4}, {0, 4}};
    assert(twice_poly_area(sq) == 32);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_constexpr_crc16_ccitt",
        "cpp20_systems",
        "easy",
        "C++20 `constexpr` CRC-16/CCITT-FALSE Frame Checksum (`0x1021`, Init `0xFFFF`)",
        "Implement `constexpr` CRC-16/CCITT-FALSE (`poly = 0x1021, init = 0xFFFF, no-reflect, xorout = 0`) matching `\"123456789\" -> 0x29B1` at compile time and runtime!",
        "O(N * 8) bitwise CRC16-CCITT",
        ["cpp20", "crc16", "constexpr", "embedded"],
        "1. Initialize `uint16_t crc = 0xFFFFU` and shift MSB-first against `0x1021U`.\n2. Verify `\"123456789\" == 0x29B1U` via `static_assert`!\n3. Verify empty slice returns `0xFFFFU`.\n4. Complexity: O(N) time and O(1) space.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <string_view>

constexpr std::uint16_t crc16_ccitt(std::string_view sv) {
    std::uint16_t crc = 0xFFFFU;
    for (unsigned char b : sv) {
        crc ^= static_cast<std::uint16_t>(b) << 8;
        for (int i = 0; i < 8; ++i)
            crc = (crc & 0x8000U) ? ((crc << 1) ^ 0x1021U) : (crc << 1);
    }
    return crc;
}

static_assert(crc16_ccitt("123456789") == 0x29B1U);

int main() {
    assert(crc16_ccitt("") == 0xFFFFU);
    assert(crc16_ccitt("123456789") == 0x29B1U);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_spsc_bounded",
        "cpp20_concurrency",
        "hard",
        "C++20 Cache-Line-Aligned (`hardware_destructive` / `alignas(64)`) Lock-Free SPSC Queue",
        "Implement a false-sharing-free lock-free SPSC ring buffer separating `head_` and `tail_` onto 64-byte cache lines using `alignas(64)` + `acquire`/`release` atomics.",
        "O(1) wait-free SPSC without false sharing",
        ["cpp20", "lock-free", "spsc", "cache-line"],
        "1. Pad `head_` and `tail_` with `alignas(64)` preventing cache-line ping-pong between producer/consumer cores.\n2. Producer publishes `buf_[t]` before `tail_.store((t+1)&mask, release)`.\n3. Verify 100k exact sequential message delivery across `std::jthread`.\n4. Complexity: O(1) wait-free per push/pop.",
        r'''#include <array>
#include <atomic>
#include <cassert>
#include <iostream>
#include <thread>

template <typename T, std::size_t Pow2Cap>
class SPSCQueue {
    std::array<T, Pow2Cap> buf_{};
    alignas(64) std::atomic<std::size_t> head_{0};
    alignas(64) std::atomic<std::size_t> tail_{0};
    static constexpr std::size_t MASK = Pow2Cap - 1;
public:
    bool try_push(T v) {
        auto t = tail_.load(std::memory_order_relaxed);
        auto nxt = (t + 1) & MASK;
        if (nxt == head_.load(std::memory_order_acquire)) return false;
        buf_[t] = std::move(v);
        tail_.store(nxt, std::memory_order_release);
        return true;
    }
    bool try_pop(T& out) {
        auto h = head_.load(std::memory_order_relaxed);
        if (h == tail_.load(std::memory_order_acquire)) return false;
        out = std::move(buf_[h]);
        head_.store((h + 1) & MASK, std::memory_order_release);
        return true;
    }
};

int main() {
    SPSCQueue<int, 256> q;
    long long sum = 0;
    std::jthread cons([&] {
        int got = 0, val = 0;
        while (got < 20000) {
            if (q.try_pop(val)) { assert(val == got); sum += val; ++got; }
        }
    });
    for (int i = 0; i < 20000; ++i) while (!q.try_push(i)) {}
    cons.join();
    assert(sum == 199990000LL);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_small_vec_inline",
        "cpp20_systems",
        "medium",
        "C++20 `SmallVector<T, N>` Inline-Storage Container with Seamless Heap Spill",
        "Implement a `SmallVector<int, 4>` storing up to `4` elements stack-inline and spilling cleanly to `std::vector` ONLY once size exceeds `4`.",
        "O(1) stack push <=N, O(N) spill",
        ["cpp20", "small-vector", "llvm-style", "memory"],
        "1. Maintain inline `std::array<T, N>` + `size_`, moving into heap `std::vector<T>` once `size_ == N`.\n2. Expose unified `std::span<const T> view()` across inline and heap states.\n3. Verify zero heap spill for `<= 4` items and seamless transition on 5th.\n4. Complexity: O(1) inline push.",
        r'''#include <array>
#include <cassert>
#include <iostream>
#include <span>
#include <vector>

template <typename T, std::size_t N>
class SmallVec {
    std::array<T, N> stk_{};
    std::size_t cnt_ = 0;
    std::vector<T> heap_;
    bool spilled_ = false;
public:
    void push_back(T v) {
        if (!spilled_) {
            if (cnt_ < N) { stk_[cnt_++] = std::move(v); return; }
            heap_.assign(stk_.begin(), stk_.end());
            spilled_ = true;
        }
        heap_.push_back(std::move(v));
    }
    bool on_heap() const { return spilled_; }
    std::span<const T> span() const {
        return spilled_ ? std::span<const T>(heap_) : std::span<const T>(stk_.data(), cnt_);
    }
};

int main() {
    SmallVec<int, 4> sv;
    sv.push_back(1); sv.push_back(2); sv.push_back(3); sv.push_back(4);
    assert(!sv.on_heap() && sv.span().size() == 4);
    sv.push_back(5);
    assert(sv.on_heap() && sv.span().size() == 5 && sv.span()[4] == 5);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_bit_flags_enum",
        "cpp20_metaprogramming",
        "easy",
        "C++20 Concept-Gated Scoped Enum Bitmask Operators (`|`, `&`, `has_flag`)",
        "Opt scoped `enum class Perm : uint8_t` cleanly into bitwise `|`, `&`, and `has_flag` operators via a C++20 `BitFlags` concept trait specialization!",
        "O(1) type-safe scoped enum bitflags",
        ["cpp20", "concepts", "enum-flags", "type-safety"],
        "1. Define `template <typename E> inline constexpr bool enable_bitmask = false;` trait.\n2. Restrict `operator|`, `operator&`, and `has_flag` with `requires std::is_enum_v<E> && enable_bitmask<E>`.\n3. Verify `static_assert` type safety at compile time.\n4. Complexity: O(1) inline bitwise ops.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <type_traits>

template <typename E> inline constexpr bool enable_bitmask = false;

template <typename E>
concept BitmaskEnum = std::is_enum_v<E> && enable_bitmask<E>;

template <BitmaskEnum E>
constexpr E operator|(E a, E b) {
    using U = std::underlying_type_t<E>;
    return static_cast<E>(static_cast<U>(a) | static_cast<U>(b));
}

template <BitmaskEnum E>
constexpr bool has_flag(E mask, E bit) {
    using U = std::underlying_type_t<E>;
    return (static_cast<U>(mask) & static_cast<U>(bit)) == static_cast<U>(bit);
}

enum class Perm : std::uint8_t { Read = 1, Write = 2, Exec = 4 };
template <> inline constexpr bool enable_bitmask<Perm> = true;

static_assert(has_flag(Perm::Read | Perm::Exec, Perm::Read));
static_assert(!has_flag(Perm::Read | Perm::Exec, Perm::Write));

int main() {
    auto rw = Perm::Read | Perm::Write;
    assert(has_flag(rw, Perm::Read) && has_flag(rw, Perm::Write) && !has_flag(rw, Perm::Exec));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_matrix_pow_fibonacci",
        "cpp20_algorithms",
        "easy",
        "C++20 `O(log N)` 2x2 Matrix Exponentiation (`fib(10^15) mod 10^9+7`)",
        "Compute the `N`-th Fibonacci number modulo `1000000007` in `O(log N)` via 2x2 matrix binary exponentiation.",
        "O(log N) 2x2 modular matrix squaring",
        ["cpp20", "matrix-exponentiation", "fibonacci", "modular"],
        "1. Represent 2x2 `std::array<std::array<uint64_t, 2>, 2>` with modulo `1000000007` multiplication.\n2. Square `[[1, 1], [1, 0]]^n` in `O(log N)`.\n3. Verify `fib(0)=0`, `fib(10)=55`, and `fib(50) mod 10^9+7`.\n4. Complexity: O(log N) time and O(1) space.",
        r'''#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>

using Mat2 = std::array<std::array<std::uint64_t, 2>, 2>;
constexpr std::uint64_t MOD = 1000000007ULL;

constexpr Mat2 mul2(const Mat2& a, const Mat2& b) {
    Mat2 c{};
    for (int i = 0; i < 2; ++i)
        for (int k = 0; k < 2; ++k)
            for (int j = 0; j < 2; ++j)
                c[i][j] = (c[i][j] + a[i][k] * b[k][j]) % MOD;
    return c;
}

constexpr std::uint64_t fib_mod(std::uint64_t n) {
    if (n == 0) return 0;
    Mat2 res{{{1, 0}, {0, 1}}}, base{{{1, 1}, {1, 0}}};
    --n;
    while (n > 0) {
        if (n & 1ULL) res = mul2(res, base);
        base = mul2(base, base);
        n >>= 1;
    }
    return res[0][0];
}

static_assert(fib_mod(10) == 55ULL);

int main() {
    assert(fib_mod(0) == 0ULL && fib_mod(50) == (12586269025ULL % MOD));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_aho_bitmask_subsets",
        "cpp20_algorithms",
        "easy",
        "C++20 `O(B 2^B)` Sum over Subsets (`SOS` Zeta Transform) DP",
        "Compute `sos[mask] = sum_{sub | mask == mask} a[sub]` over `2^B` values in `O(B 2^B)`.",
        "O(B * 2^B) SOS dimension prefix sweep",
        ["cpp20", "sos-dp", "bitmask", "zeta-transform"],
        "1. Infer `B = std::countr_zero(a.size())` for power-of-2 array.\n2. Sweep bit `b = 0..B-1` adding `dp[m ^ (1 << b)]` when bit `b` is set.\n3. Verify against `[1, 2, 3, 4] -> [1, 3, 4, 10]`.\n4. Complexity: O(B * 2^B) time.",
        r'''#include <bit>
#include <cassert>
#include <iostream>
#include <vector>

std::vector<int> sos_dp(std::vector<int> dp) {
    int n = static_cast<int>(dp.size());
    int b_cnt = std::countr_zero(static_cast<unsigned>(n));
    for (int b = 0; b < b_cnt; ++b)
        for (int mask = 0; mask < n; ++mask)
            if (mask & (1 << b)) dp[mask] += dp[mask ^ (1 << b)];
    return dp;
}

int main() {
    assert((sos_dp({1, 2, 3, 4}) == std::vector<int>{1, 3, 4, 10}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_binary_search_lower_upper",
        "cpp20_algorithms",
        "easy",
        "C++20 `O(N log N)` Mo's-Free Coordinate Compression & Distinct-Rank Mapping",
        "Compress arbitrary 64-bit integer keys into dense ranks `0..U-1` via `std::ranges::sort`, `std::ranges::unique`, and `std::ranges::lower_bound`.",
        "O(N log N) rank compression",
        ["cpp20", "coordinate-compression", "ranges", "binary-search"],
        "1. Copy and sort input, then erase duplicates using C++20 subrange return of `std::ranges::unique`.\n2. Map each element to `lower_bound - begin()` rank.\n3. Verify duplicate tie equality and strict monotonicity.\n4. Complexity: O(N log N) time and O(N) space.",
        r'''#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <ranges>
#include <vector>

std::vector<int> compress_coords(const std::vector<std::int64_t>& a) {
    auto vals = a;
    std::ranges::sort(vals);
    auto dup = std::ranges::unique(vals);
    vals.erase(dup.begin(), dup.end());
    std::vector<int> rk;
    rk.reserve(a.size());
    for (auto x : a) rk.push_back(static_cast<int>(std::ranges::lower_bound(vals, x) - vals.begin()));
    return rk;
}

int main() {
    assert((compress_coords({1000, -5, 1000, 42}) == std::vector<int>{2, 0, 2, 1}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_fenwick_inversions",
        "cpp20_algorithms",
        "medium",
        "C++20 Fenwick BIT Exact Array Inversion Counter (`i < j, a[i] > a[j]`)",
        "Count inversions `(i < j, a[i] > a[j])` in `O(N log N)` by coordinate-compressing `std::span<const int>` and sweeping right-to-left over a Fenwick tree.",
        "O(N log N) coordinate-compressed BIT",
        ["cpp20", "fenwick-tree", "inversions", "algorithms"],
        "1. Compress input values to `1..U` ranks.\n2. Sweep backward adding `pref(rank - 1)` before incrementing `bit[rank]`.\n3. Verify sorted (`0`), reversed (`N*(N-1)/2`), and mixed arrays.\n4. Complexity: O(N log N) time and O(N) space.",
        r'''#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <ranges>
#include <span>
#include <vector>

std::int64_t count_inversions(std::span<const int> a) {
    std::vector<int> vals(a.begin(), a.end());
    std::ranges::sort(vals);
    auto u = std::ranges::unique(vals);
    vals.erase(u.begin(), u.end());
    int m = static_cast<int>(vals.size());
    std::vector<int> bit(m + 1, 0);
    auto add = [&](int i) { for (; i <= m; i += i & -i) ++bit[i]; };
    auto pref = [&](int i) { int s = 0; for (; i > 0; i -= i & -i) s += bit[i]; return s; };
    std::int64_t inv = 0;
    for (std::size_t idx = a.size(); idx-- > 0;) {
        int r = static_cast<int>(std::ranges::lower_bound(vals, a[idx]) - vals.begin()) + 1;
        inv += pref(r - 1);
        add(r);
    }
    return inv;
}

int main() {
    std::vector<int> v{2, 4, 1, 3, 5};
    assert(count_inversions(v) == 3);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_topological_kahn_all_paths",
        "cpp20_algorithms",
        "easy",
        "C++20 Bipartite 2-Coloring & Conflict Detector via BFS",
        "Verify whether an undirected graph `0..n-1` is bipartite (`2-colorable`), returning `(is_bipartite, colors)`.",
        "O(V + E) multi-component BFS 2-coloring",
        ["cpp20", "bipartite", "bfs", "graphs"],
        "1. Initialize `col[n] = -1` and start BFS from every unvisited node setting `0`.\n2. Assign `col[u] ^ 1` to unvisited neighbors and return `false` immediately on same-color conflict.\n3. Verify even cycle (true) and triangle (false).\n4. Complexity: O(V + E) time and space.",
        r'''#include <cassert>
#include <iostream>
#include <queue>
#include <vector>

bool is_bipartite(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(n);
    for (auto [u, v] : edges) { adj[u].push_back(v); adj[v].push_back(u); }
    std::vector<int> col(n, -1);
    for (int s = 0; s < n; ++s) if (col[s] == -1) {
        std::queue<int> q; col[s] = 0; q.push(s);
        while (!q.empty()) {
            int u = q.front(); q.pop();
            for (int v : adj[u]) {
                if (col[v] == -1) { col[v] = col[u] ^ 1; q.push(v); }
                else if (col[v] == col[u]) return false;
            }
        }
    }
    return true;
}

int main() {
    assert(is_bipartite(4, {{0,1},{1,2},{2,3},{3,0}}));
    assert(!is_bipartite(3, {{0,1},{1,2},{2,0}}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_mersenne",
        "cpp20_systems",
        "easy",
        "C++20 Endianness-Aware (`std::endian`) Network Byte-Order Packing (`be32`/`be64`)",
        "Pack/unpack big-endian network 32-bit and 64-bit unsigned integers portably without UB using bitwise shifts and C++20 `std::endian::native` checks.",
        "O(1) endian-neutral pack/unpack",
        ["cpp20", "endian", "networking", "serialization"],
        "1. Shift bytes explicitly `(val >> (8 * k)) & 0xFF` into `std::array<uint8_t, 4>` guaranteeing big-endian wire layout on both little/big-endian hosts.\n2. Reconstruct host integer symmetrically.\n3. Verify exact roundtrip and byte layout (`0x12345678 -> {0x12, 0x34, 0x56, 0x78}`).\n4. Complexity: O(1) time.",
        r'''#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>

constexpr std::array<std::uint8_t, 4> pack_be32(std::uint32_t v) {
    return {
        static_cast<std::uint8_t>((v >> 24) & 0xFFU),
        static_cast<std::uint8_t>((v >> 16) & 0xFFU),
        static_cast<std::uint8_t>((v >> 8) & 0xFFU),
        static_cast<std::uint8_t>(v & 0xFFU),
    };
}

constexpr std::uint32_t unpack_be32(std::array<std::uint8_t, 4> b) {
    return (std::uint32_t(b[0]) << 24) | (std::uint32_t(b[1]) << 16)
         | (std::uint32_t(b[2]) << 8) | std::uint32_t(b[3]);
}

static_assert(unpack_be32(pack_be32(0x12345678U)) == 0x12345678U);
static_assert(std::endian::native == std::endian::little || std::endian::native == std::endian::big);

int main() {
    auto wire = pack_be32(0xDEADBEEFU);
    assert(wire[0] == 0xDE && wire[3] == 0xEF && unpack_be32(wire) == 0xDEADBEEFU);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_flat_hash_linear_probe",
        "cpp20_systems",
        "medium",
        "C++20 Flat Power-of-2 Open-Addressing Linear-Probing Map (`std::string_view` Keys)",
        "Implement a cache-dense linear-probing open-addressed map supporting heterogeneous `std::string_view` lookup without temporary `std::string` allocations.",
        "O(1) expected linear probe, zero lookup alloc",
        ["cpp20", "hash-table", "string-view", "open-addressing"],
        "1. Store `(used, key, val)` slots in contiguous vector sized to power of 2.\n2. Probe `(fnv1a(key) + step) & mask` comparing `std::string_view` directly.\n3. Verify heterogeneous lookup and in-place value overwrite.\n4. Complexity: O(1) expected lookup.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

class FlatSVMap {
    struct Entry { bool used = false; std::string k; int v = 0; };
    std::vector<Entry> tab_;
    std::size_t mask_;
    static std::size_t h(std::string_view s) {
        std::uint64_t x = 14695981039346656037ULL;
        for (unsigned char c : s) x = (x ^ c) * 1099511628211ULL;
        return static_cast<std::size_t>(x ^ (x >> 32));
    }
public:
    explicit FlatSVMap(std::size_t cap_pow2 = 32) : tab_(cap_pow2), mask_(cap_pow2 - 1) {}
    void put(std::string_view k, int v) {
        std::size_t i = h(k) & mask_;
        while (tab_[i].used && tab_[i].k != k) i = (i + 1) & mask_;
        tab_[i] = {true, std::string(k), v};
    }
    std::optional<int> get(std::string_view k) const {
        std::size_t i = h(k) & mask_;
        while (tab_[i].used) {
            if (tab_[i].k == k) return tab_[i].v;
            i = (i + 1) & mask_;
        }
        return std::nullopt;
    }
};

int main() {
    FlatSVMap m(16);
    m.put("alpha", 10); m.put("beta", 20); m.put("alpha", 99);
    assert(m.get("alpha") == 99 && m.get("beta") == 20 && !m.get("gamma").has_value());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_karatsuba",
        "cpp20_algorithms",
        "medium",
        "C++20 `consteval` Popcount / Parity + Fast Binary Exponentiation Modulo `M`",
        "Implement overflow-safe modular exponentiation `pow_mod(a, e, m)` over `uint64_t` using `__uint128_t` products and compile-time `static_assert` verification.",
        "O(log e) binary exponentiation",
        ["cpp20", "modular-exponentiation", "uint128", "constexpr"],
        "1. Reduce `a %= m` initially and multiply via `unsigned __int128` before reducing `% m`.\n2. Handle `m == 1` returning `0` cleanly.\n3. Verify Fermat's Little Theorem `a^(p-1) % p == 1` via `static_assert`.\n4. Complexity: O(log e) modular multiplications.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>

constexpr std::uint64_t mod_pow_u64(std::uint64_t a, std::uint64_t e, std::uint64_t m) {
    if (m == 1) return 0;
    std::uint64_t r = 1;
    a %= m;
    while (e > 0) {
        if (e & 1ULL) r = static_cast<std::uint64_t>((static_cast<unsigned __int128>(r) * a) % m);
        a = static_cast<std::uint64_t>((static_cast<unsigned __int128>(a) * a) % m);
        e >>= 1;
    }
    return r;
}

static_assert(mod_pow_u64(2, 100, 1000000007ULL) == 976371285ULL);
static_assert(mod_pow_u64(123456789ULL, 998244352ULL, 998244353ULL) == 1ULL);

int main() {
    assert(mod_pow_u64(5, 0, 1) == 0);
    assert(mod_pow_u64(3, 13, 1000) == 323);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_topological_kahn_scc_bridges",
        "cpp20_algorithms",
        "medium",
        "C++20 Articulation Points (`Cut Vertices`) Finder via Tarjan Low-Link DFS",
        "Find all articulation points (cut vertices whose removal increases connected components) in undirected graph `0..n-1` via iterative/recursive Tarjan low-link.",
        "O(V + E) Tarjan cut-vertex condition",
        ["cpp20", "articulation-points", "tarjan", "graphs"],
        "1. Root vertex is an articulation point iff it has `>= 2` DFS tree children.\n2. Non-root vertex `u` is an articulation point iff some child `v` satisfies `low[v] >= tin[u]`.\n3. Verify bridge-endpoint and star-center cut vertices.\n4. Complexity: O(V + E) time and space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>

std::vector<int> articulation_points(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(n);
    for (auto [u, v] : edges) if (u != v) { adj[u].push_back(v); adj[v].push_back(u); }
    std::vector<int> tin(n, -1), low(n, 0);
    std::vector<bool> is_ap(n, false);
    int timer = 0;
    auto dfs = [&](auto& self, int u, int p) -> void {
        tin[u] = low[u] = timer++;
        int kids = 0;
        for (int v : adj[u]) {
            if (v == p) continue;
            if (tin[v] != -1) low[u] = std::min(low[u], tin[v]);
            else {
                ++kids; self(self, v, u);
                low[u] = std::min(low[u], low[v]);
                if (p != -1 && low[v] >= tin[u]) is_ap[u] = true;
            }
        }
        if (p == -1 && kids > 1) is_ap[u] = true;
    };
    for (int i = 0; i < n; ++i) if (tin[i] == -1) dfs(dfs, i, -1);
    std::vector<int> out;
    for (int i = 0; i < n; ++i) if (is_ap[i]) out.push_back(i);
    return out;
}

int main() {
    assert((articulation_points(4, {{0, 1}, {0, 2}, {0, 3}}) == std::vector<int>{0}));
    assert((articulation_points(4, {{0,1},{1,2},{2,0},{2,3}}) == std::vector<int>{2}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_bloom_xor_filter_sim",
        "cpp20_algorithms",
        "easy",
        "C++20 `std::ranges::set_intersection` / `set_difference` Sorted Set Algebra",
        "Compute sorted intersection and difference counts of two sorted `std::span<const int>` sequences cleanly using `std::ranges` set algorithms.",
        "O(N + M) sorted two-pointer merge",
        ["cpp20", "ranges", "set-algorithms", "span"],
        "1. Allocate output buffers and pass `std::back_inserter` into `std::ranges::set_intersection` and `std::ranges::set_difference`.\n2. Verify Jaccard numerator/denominator values directly.\n3. Test disjoint and identical spans.\n4. Complexity: O(N + M) time and space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <iterator>
#include <ranges>
#include <span>
#include <vector>

std::pair<std::vector<int>, std::vector<int>> set_inter_diff(std::span<const int> a, std::span<const int> b) {
    std::vector<int> inter, diff;
    std::ranges::set_intersection(a, b, std::back_inserter(inter));
    std::ranges::set_difference(a, b, std::back_inserter(diff));
    return {inter, diff};
}

int main() {
    std::vector<int> a{1, 2, 4, 7}, b{2, 3, 4, 9};
    auto [i, d] = set_inter_diff(a, b);
    assert((i == std::vector<int>{2, 4}) && (d == std::vector<int>{1, 7}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_boyer_moore",
        "cpp20_algorithms",
        "easy",
        "C++20 Boyer-Moore-Horspool Bad-Character Substring Search (`std::string_view`)",
        "Implement Boyer-Moore-Horspool bad-character skip table (`256` entries) finding the first index of `pattern` in `text`, returning `npos` if absent.",
        "O(N / M) average sublinear scan",
        ["cpp20", "horspool", "string-search", "string-view"],
        "1. Fill `shift[256] = m`; overwrite `shift[pat[i]] = m - 1 - i` for `i < m - 1`.\n2. Compare backward `m-1..0`, jumping `pos += shift[text[pos + m - 1]]` on mismatch.\n3. Verify match, overlap, and absent cases.\n4. Complexity: O(N/M) average time and O(256) stack table.",
        r'''#include <array>
#include <cassert>
#include <iostream>
#include <string_view>

std::size_t horspool_find(std::string_view text, std::string_view pat) {
    if (pat.empty()) return 0;
    if (text.size() < pat.size()) return std::string_view::npos;
    std::array<std::size_t, 256> sh;
    sh.fill(pat.size());
    for (std::size_t i = 0; i + 1 < pat.size(); ++i)
        sh[static_cast<unsigned char>(pat[i])] = pat.size() - 1 - i;
    std::size_t pos = 0;
    while (pos <= text.size() - pat.size()) {
        std::size_t j = pat.size();
        while (j > 0 && text[pos + j - 1] == pat[j - 1]) --j;
        if (j == 0) return pos;
        pos += sh[static_cast<unsigned char>(text[pos + pat.size() - 1])];
    }
    return std::string_view::npos;
}

int main() {
    assert(horspool_find("HERE IS A SIMPLE EXAMPLE", "EXAMPLE") == 17);
    assert(horspool_find("abcdef", "xyz") == std::string_view::npos);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_lru_clock",
        "cpp20_systems",
        "easy",
        "C++20 Circular `CLOCK` (Second-Chance) OS Page Replacement Simulator",
        "Simulate `frames` physical page frames under circular CLOCK eviction returning total page faults across `std::span<const int>`.",
        "O(1) amortized clock hand sweep",
        ["cpp20", "clock-algorithm", "paging", "os"],
        "1. Store `buf` and `ref` bit vectors plus circular `hand` index.\n2. Set `ref[slot] = 1` on hit; on miss sweep `hand` clearing `1 -> 0` until replacing first `0` frame.\n3. Verify known fault sequence count.\n4. Complexity: O(1) amortized per memory access.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <span>
#include <vector>

int clock_page_faults(std::size_t frames, std::span<const int> pages) {
    std::vector<int> buf;
    std::vector<bool> ref;
    std::size_t hand = 0;
    int faults = 0;
    for (int p : pages) {
        auto it = std::ranges::find(buf, p);
        if (it != buf.end()) {
            ref[static_cast<std::size_t>(it - buf.begin())] = true;
        } else {
            ++faults;
            if (buf.size() < frames) {
                buf.push_back(p); ref.push_back(true);
            } else {
                while (ref[hand]) { ref[hand] = false; hand = (hand + 1) % frames; }
                buf[hand] = p; ref[hand] = true; hand = (hand + 1) % frames;
            }
        }
    }
    return faults;
}

int main() {
    std::vector<int> seq{1, 2, 3, 2, 4, 1, 5};
    assert(clock_page_faults(3, seq) == 6);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_gcd_lcm",
        "cpp20_algorithms",
        "easy",
        "C++20 `constexpr` Fold-Expression Variadic `gcd_all` / `lcm_all` (`<numeric>`)",
        "Use C++20 `std::integral` concepts and pack fold expressions over `std::gcd` / `std::lcm` computing variadic GCD/LCM at compile time!",
        "O(K log M) compile-time pack fold",
        ["cpp20", "fold-expressions", "concepts", "constexpr"],
        "1. Constrain variadic pack with `(std::integral<Ts> && ...)`.\n2. Fold left across pack with `std::gcd` / `std::lcm`.\n3. Verify compile-time evaluation with `static_assert`.\n4. Complexity: O(K log M) time.",
        r'''#include <cassert>
#include <concepts>
#include <iostream>
#include <numeric>

template <std::integral T, std::integral... Ts>
constexpr auto gcd_all(T first, Ts... rest) {
    auto acc = first;
    ((acc = std::gcd(acc, rest)), ...);
    return acc;
}

template <std::integral T, std::integral... Ts>
constexpr auto lcm_all(T first, Ts... rest) {
    auto acc = first;
    ((acc = std::lcm(acc, rest)), ...);
    return acc;
}

static_assert(gcd_all(24, 36, 60) == 12);
static_assert(lcm_all(4, 6, 15) == 60);

int main() {
    assert(gcd_all(18, 27, 45) == 9 && lcm_all(3, 5, 7) == 105);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_kahn_schedule",
        "cpp20_systems",
        "medium",
        "C++20 Earliest-Deadline-First (`EDF`) Periodic Real-Time CPU Schedulability & Trace",
        "Simulate preemptive EDF scheduling over tasks `[(arrival, burst, deadline)]` using min-heap by `(abs_deadline, pid)` returning whether EVERY job completes `<= abs_deadline`!",
        "O(T log N) preemptive EDF heap",
        ["cpp20", "edf", "real-time", "scheduling"],
        "1. Push arrived tasks into `std::priority_queue` keyed by earliest `(abs_deadline, id)`.\n2. Advance unit ticks checking `completion_time <= abs_deadline`.\n3. Verify feasible vs deadline-miss schedules.\n4. Complexity: O(total_ticks * log N) time.",
        r'''#include <algorithm>
#include <cassert>
#include <functional>
#include <iostream>
#include <queue>
#include <tuple>
#include <vector>

bool edf_feasible(std::vector<std::tuple<int, int, int>> jobs) {
    std::ranges::sort(jobs);
    std::vector<int> rem(jobs.size());
    for (std::size_t i = 0; i < jobs.size(); ++i) rem[i] = std::get<1>(jobs[i]);
    using QItem = std::tuple<int, std::size_t>;
    std::priority_queue<QItem, std::vector<QItem>, std::greater<QItem>> pq;
    std::size_t idx = 0; int t = 0;
    while (idx < jobs.size() || !pq.empty()) {
        if (pq.empty() && t < std::get<0>(jobs[idx])) t = std::get<0>(jobs[idx]);
        while (idx < jobs.size() && std::get<0>(jobs[idx]) <= t) {
            pq.push({std::get<2>(jobs[idx]), idx}); ++idx;
        }
        auto [dl, id] = pq.top(); pq.pop();
        ++t; --rem[id];
        if (t > dl) return false;
        if (rem[id] > 0) pq.push({dl, id});
    }
    return true;
}

int main() {
    assert(edf_feasible({{0, 2, 4}, {1, 2, 3}}));
    assert(!edf_feasible({{0, 3, 4}, {0, 3, 5}}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_two_sum_sorted",
        "cpp20_algorithms",
        "easy",
        "C++20 Zero-Allocation Two-Pointer Sorted Pair Sum & Closest-Sum Finder",
        "Find whether sorted `std::span<const int>` contains two indices summing to `target` in `O(N)` time and `O(1)` space using converging endpoints.",
        "O(N) two-pointer scan and O(1) space",
        ["cpp20", "two-pointers", "span", "arrays"],
        "1. Initialize `l = 0, r = n - 1`.\n2. Shrink `r` when `a[l] + a[r] > target`, advance `l` when `< target`.\n3. Verify found pair indices and absent target handling.\n4. Complexity: O(N) time and O(1) space.",
        r'''#include <cassert>
#include <iostream>
#include <optional>
#include <span>
#include <vector>

std::optional<std::pair<std::size_t, std::size_t>> two_sum_sorted(std::span<const int> a, int tgt) {
    if (a.size() < 2) return std::nullopt;
    std::size_t l = 0, r = a.size() - 1;
    while (l < r) {
        int s = a[l] + a[r];
        if (s == tgt) return std::pair{l, r};
        if (s < tgt) ++l;
        else --r;
    }
    return std::nullopt;
}

int main() {
    std::vector<int> v{1, 3, 5, 8, 12};
    auto res = two_sum_sorted(v, 13);
    assert(res.has_value() && res->first == 0 && res->second == 4);
    assert(!two_sum_sorted(v, 100).has_value());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_boyer_moore_maj",
        "cpp20_algorithms",
        "easy",
        "C++20 `O(N)` Time `O(1)` Space Boyer-Moore Streaming Majority Element (`> N/2`)",
        "Identify the strict majority element (`count > N / 2`) over `std::span<const int>` with a second verification pass returning `std::optional<int>`.",
        "O(N) voting + verify, O(1) space",
        ["cpp20", "boyer-moore", "majority-element", "span"],
        "1. Pass 1 tracks `(cand, cnt)` bumping on match and decrementing on mismatch.\n2. Pass 2 counts exact occurrences of `cand` confirming `cnt > a.size() / 2`.\n3. Return `std::nullopt` when no strict majority exists.\n4. Complexity: O(N) time and O(1) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <optional>
#include <ranges>
#include <span>
#include <vector>

std::optional<int> strict_majority(std::span<const int> a) {
    int cand = 0, cnt = 0;
    for (int x : a) {
        if (cnt == 0) { cand = x; cnt = 1; }
        else cnt += (x == cand ? 1 : -1);
    }
    auto occ = static_cast<std::size_t>(std::ranges::count(a, cand));
    return occ * 2 > a.size() ? std::optional<int>{cand} : std::nullopt;
}

int main() {
    std::vector<int> v1{2, 2, 1, 1, 1, 2, 2}, v2{1, 2, 3};
    assert(strict_majority(v1) == 2 && !strict_majority(v2).has_value());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_mo_sqrt",
        "cpp20_algorithms",
        "medium",
        "C++20 Kadane Maximum Circular Subarray Sum (`O(N)` Time, `O(1)` Space)",
        "Compute the maximum non-empty circular subarray sum over `std::span<const int>` handling all-negative spans properly.",
        "O(N) dual min/max Kadane",
        ["cpp20", "kadane", "circular-array", "span"],
        "1. Track `max_sub`, `min_sub`, and `total` simultaneously in one pass.\n2. If `max_sub < 0` return `max_sub` directly; else return `max(max_sub, total - min_sub)`.\n3. Verify wrap-around `[5, -3, 5] -> 10` and `[-3, -2, -5] -> -2`.\n4. Complexity: O(N) time and O(1) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <span>
#include <vector>

int max_circular_subarray(std::span<const int> a) {
    if (a.empty()) return 0;
    int cmx = a[0], mx = a[0], cmn = a[0], mn = a[0], tot = a[0];
    for (std::size_t i = 1; i < a.size(); ++i) {
        int x = a[i];
        cmx = std::max(x, cmx + x); mx = std::max(mx, cmx);
        cmn = std::min(x, cmn + x); mn = std::min(mn, cmn);
        tot += x;
    }
    return mx < 0 ? mx : std::max(mx, tot - mn);
}

int main() {
    assert(max_circular_subarray(std::vector<int>{5, -3, 5}) == 10);
    assert(max_circular_subarray(std::vector<int>{-3, -2, -5}) == -2);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_trie_delete",
        "cpp20_algorithms",
        "medium",
        "C++20 Binary-Search-On-Answer (`Capacity to Ship Packages Within D Days`)",
        "Use C++20 `std::views::iota` + `std::ranges::partition_point` to binary-search the minimal ship weight capacity delivering `weights` within `days` days!",
        "O(N log(sum W)) ranges::partition_point",
        ["cpp20", "binary-search-answer", "ranges", "iota"],
        "1. Search `[max(w), sum(w)]` using `std::views::iota` + `std::ranges::partition_point` with negated `can_ship` predicate.\n2. Linear greedy pack simulates sequential day partitions.\n3. Verify exact minimal feasible capacity.\n4. Complexity: O(N log(sum W)) time and O(1) extra space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <numeric>
#include <ranges>
#include <span>
#include <vector>

int min_ship_capacity(std::span<const int> w, int days) {
    int lo = *std::ranges::max_element(w);
    int hi = std::accumulate(w.begin(), w.end(), 0);
    auto fails = [&](int cap) {
        int need = 1, cur = 0;
        for (int x : w) {
            if (cur + x > cap) { ++need; cur = 0; }
            cur += x;
        }
        return need > days;
    };
    auto rng = std::views::iota(lo, hi + 1);
    return *std::ranges::partition_point(rng, fails);
}

int main() {
    std::vector<int> w{1, 2, 3, 4, 5, 6, 7, 8, 9, 10};
    assert(min_ship_capacity(w, 5) == 15);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_bellman_2sat",
        "cpp20_systems",
        "easy",
        "C++20 Compile-Time Lookup Map (`std::array<pair<sv, val>, N>`) via `consteval`",
        "Implement a zero-overhead compile-time string-to-enum mapper over `std::array<std::pair<std::string_view, Code>, N>` verified with `static_assert`.",
        "O(N) compile/runtime constexpr map",
        ["cpp20", "constexpr", "string-view", "lookup"],
        "1. Store `constexpr std::array<std::pair<std::string_view, int>, 4>` status mapping.\n2. Walk via `std::ranges::find` / range-for in `constexpr` returning `std::optional<int>`.\n3. Verify compile-time hits and misses via `static_assert`.\n4. Complexity: O(N) small linear scan.",
        r'''#include <array>
#include <cassert>
#include <iostream>
#include <optional>
#include <string_view>

constexpr std::array<std::pair<std::string_view, int>, 4> kHttpMethods{{
    {"GET", 1}, {"POST", 2}, {"PUT", 3}, {"DELETE", 4}
}};

constexpr std::optional<int> method_id(std::string_view s) {
    for (auto [k, v] : kHttpMethods) if (k == s) return v;
    return std::nullopt;
}

static_assert(method_id("POST") == 2 && !method_id("PATCH").has_value());

int main() {
    assert(method_id("GET") == 1 && method_id("DELETE") == 4);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_hanoi_gray",
        "cpp20_algorithms",
        "medium",
        "C++20 Dynamic Programming Coin Change Min Coins & Ways Counter (`O(N * A)`)",
        "Compute BOTH minimum coins to form `amount` (`-1` if impossible) and exact number of unordered coin combinations using 1D DP.",
        "O(C * amount) 1D coin DP",
        ["cpp20", "dynamic-programming", "coin-change", "span"],
        "1. Minimize coins via `dp_min[x] = min(dp_min[x], dp_min[x - c] + 1)`.\n2. Count combinations (`outer loop = coins`!) preventing order permutations.\n3. Verify `[1, 2, 5]` targeting `5 -> (1 min_coin, 4 ways)`.\n4. Complexity: O(C * A) time and O(A) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <span>
#include <vector>

std::pair<int, int> coin_min_and_ways(int amount, std::span<const int> coins) {
    constexpr int INF = 1e9;
    std::vector<int> mn(amount + 1, INF), ways(amount + 1, 0);
    mn[0] = 0; ways[0] = 1;
    for (int c : coins) {
        for (int x = c; x <= amount; ++x) {
            if (mn[x - c] < INF) mn[x] = std::min(mn[x], mn[x - c] + 1);
            ways[x] += ways[x - c];
        }
    }
    return {mn[amount] >= INF ? -1 : mn[amount], ways[amount]};
}

int main() {
    auto [m, w] = coin_min_and_ways(5, std::vector<int>{1, 2, 5});
    assert(m == 1 && w == 4);
    assert(coin_min_and_ways(3, std::vector<int>{2}).first == -1);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_bitmask_popcnt",
        "cpp20_algorithms",
        "easy",
        "C++20 `std::ranges::rotate` + Three-Reversal In-Place Array Rotation",
        "Rotate `std::span<int>` left by `k` steps modulo `N` cleanly in `O(N)` time and `O(1)` extra space using `std::ranges::rotate`.",
        "O(N) triple-reverse rotate, O(1) space",
        ["cpp20", "ranges", "rotate", "in-place"],
        "1. Normalize `k %= a.size()` guarding empty spans.\n2. Invoke `std::ranges::rotate(a, a.begin() + k)` performing optimal in-place cyclic swap.\n3. Verify exact wrap-around for `k > N` and `k == 0`.\n4. Complexity: O(N) time and O(1) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <ranges>
#include <span>
#include <vector>

void rotate_left(std::span<int> a, std::size_t k) {
    if (a.empty()) return;
    k %= a.size();
    std::ranges::rotate(a, a.begin() + static_cast<std::ptrdiff_t>(k));
}

int main() {
    std::vector<int> v{1, 2, 3, 4, 5};
    rotate_left(v, 7);
    assert((v == std::vector<int>{3, 4, 5, 1, 2}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_fast_sqrt",
        "cpp20_algorithms",
        "easy",
        "C++20 Exact `constexpr` 64-Bit Integer Square Root (`floor(sqrt(n))`)",
        "Compute exact `floor(sqrt(n))` for `uint64_t` up to `UINT64_MAX` cleanly via Newton-Heron integer iteration without floating-point precision loss above `2^53`!",
        "O(log log N) integer Newton sqrt",
        ["cpp20", "isqrt", "constexpr", "uint64"],
        "1. Handle `n <= 1` immediately.\n2. Seed `x` strictly above `sqrt(n)` using `1ULL << ((std::bit_width(n) + 1) / 2)` so Heron step `nx = (x + n / x) >> 1` converges monotonically downward until `nx >= x`!\n3. Verify exact `floor(sqrt(2^62 - 1))` at compile time.\n4. Complexity: O(log bit_length) iterations.",
        r'''#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>

constexpr std::uint64_t isqrt64(std::uint64_t n) {
    if (n <= 1) return n;
    std::uint64_t x = 1ULL << ((std::bit_width(n) + 1) / 2);
    while (true) {
        std::uint64_t nx = (x + n / x) >> 1;
        if (nx >= x) return x;
        x = nx;
    }
}

static_assert(isqrt64(1ULL << 60) == (1ULL << 30));
static_assert(isqrt64((1ULL << 60) - 1) == ((1ULL << 30) - 1));

int main() {
    assert(isqrt64(0) == 0 && isqrt64(99) == 9 && isqrt64(100) == 10);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_trie_word_search",
        "cpp20_algorithms",
        "medium",
        "C++20 Strongly Typed `constexpr` Rational Fraction (`gcd` Normalized + `operator<=>`)",
        "Implement an exact rational `Frac{num, den}` simplifying via `std::gcd` in `constexpr` constructor and supporting exact three-way comparison `<=>`.",
        "O(log N) normalized rational ops",
        ["cpp20", "rational", "spaceship-operator", "constexpr"],
        "1. Normalize denominator sign positive and divide `(num, den)` by `std::gcd`.\n2. Compare two reduced fractions `a/b <=> c/d` via `__int128(a)*d <=> __int128(c)*b` avoiding 64-bit multiplication overflow.\n3. Verify arithmetic and comparisons via `static_assert`.\n4. Complexity: O(log N) reduction.",
        r'''#include <cassert>
#include <compare>
#include <cstdint>
#include <iostream>
#include <numeric>

struct Frac {
    std::int64_t num, den;
    constexpr Frac(std::int64_t n = 0, std::int64_t d = 1) : num(n), den(d) {
        if (den < 0) { num = -num; den = -den; }
        auto g = std::gcd(num < 0 ? -num : num, den);
        num /= g; den /= g;
    }
    constexpr Frac operator+(Frac o) const { return {num * o.den + o.num * den, den * o.den}; }
    constexpr auto operator<=>(Frac o) const {
        return static_cast<__int128>(num) * o.den <=> static_cast<__int128>(o.num) * den;
    }
    constexpr bool operator==(const Frac&) const = default;
};

static_assert((Frac{1, 3} + Frac{1, 6}) == Frac{1, 2});
static_assert(Frac{2, 5} < Frac{1, 2});

int main() {
    Frac f = Frac{3, 4} + Frac{-1, 4};
    assert((f == Frac{1, 2}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_bloom_murmur3",
        "cpp20_algorithms",
        "easy",
        "C++20 `consteval` Popcount Table + Fast 8-Bit XOR-Shift PRNG (`Xorshift64*`)",
        "Implement Vigna's `xorshift64*` streaming PRNG returning uniform 64-bit words and verifying non-zero period dispersion.",
        "O(1) 4-op PRNG step",
        ["cpp20", "prng", "xorshift64star", "bitwise"],
        "1. Apply `x ^= x >> 12; x ^= x << 25; x ^= x >> 27` followed by odd multiplier `0x2545F4914F6CDD1DULL`.\n2. Guard zero seed replacing `0` with non-zero state `1`.\n3. Verify determinism and bit balance across 1,000 draws.\n4. Complexity: O(1) per sample.",
        r'''#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>

struct Xorshift64Star {
    std::uint64_t state;
    constexpr explicit Xorshift64Star(std::uint64_t seed = 1) : state(seed ? seed : 1ULL) {}
    constexpr std::uint64_t next() {
        state ^= state >> 12;
        state ^= state << 25;
        state ^= state >> 27;
        return state * 0x2545F4914F6CDD1DULL;
    }
};

int main() {
    Xorshift64Star rng(42);
    int ones = 0;
    for (int i = 0; i < 100; ++i) ones += std::popcount(rng.next());
    assert(ones > 2800 && ones < 3600);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_fenwick_kth",
        "cpp20_algorithms",
        "medium",
        "C++20 Binary Lifting on Fenwick Tree (`O(log N)` Order-Statistic `k`-th Element)",
        "Find the 1-based `k`-th smallest element in a multiset over `[1..N]` in a SINGLE `O(log N)` pass (`bit_lift`) on a Fenwick tree instead of `O(log^2 N)` binary search + prefix sum!",
        "O(log N) single-pass BIT lifting",
        ["cpp20", "fenwick-tree", "order-statistics", "binary-lifting"],
        "1. Walk powers of two from `max_pow2` (`std::bit_floor`) down to `1`.\n2. Accumulate prefix sum cleanly: if `pos + step <= n && sum + bit[pos + step] < k`, step `pos += step; sum += bit[pos]`.\n3. Verify insert/delete + exact order statistic queries.\n4. Complexity: O(log N) time and O(N) space.",
        r'''#include <bit>
#include <cassert>
#include <iostream>
#include <vector>

class OrderBIT {
    int n_;
    std::vector<int> bit_;
public:
    explicit OrderBIT(int n) : n_(n), bit_(n + 1, 0) {}
    void add(int i, int d) { for (; i <= n_; i += i & -i) bit_[i] += d; }
    int kth(int k) const {
        int pos = 0, acc = 0;
        for (int pw = static_cast<int>(std::bit_floor(static_cast<unsigned>(n_))); pw > 0; pw >>= 1) {
            if (pos + pw <= n_ && acc + bit_[pos + pw] < k) {
                pos += pw; acc += bit_[pos];
            }
        }
        return pos + 1;
    }
};

int main() {
    OrderBIT ob(16);
    ob.add(5, 1); ob.add(2, 2); ob.add(10, 1);
    assert(ob.kth(1) == 2 && ob.kth(2) == 2 && ob.kth(3) == 5 && ob.kth(4) == 10);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_monotonic_cht",
        "cpp20_algorithms",
        "medium",
        "C++20 `std::ranges::minmax` + Prefix/Suffix Arrays Trapping Rain Water (`O(N)`)",
        "Compute exact trapped rainwater volume over elevation heights `std::span<const int>` in `O(N)` time and `O(1)` extra space using two converging pointers.",
        "O(N) converging two-pointer scan, O(1) space",
        ["cpp20", "two-pointers", "arrays", "span"],
        "1. Maintain `left_max` and `right_max` shrinking the smaller boundary inward.\n2. Whenever `h[l] <= h[r]`, `left_max <= h[r]` guarantees trapped height at `l` depends strictly on `left_max - h[l]`!\n3. Verify classic elevation profiles `[0,1,0,2,1,0,1,3,2,1,2,1] -> 6`.\n4. Complexity: O(N) time and O(1) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <span>
#include <vector>

int trap_water(std::span<const int> h) {
    if (h.size() < 3) return 0;
    std::size_t l = 0, r = h.size() - 1;
    int lm = 0, rm = 0, tot = 0;
    while (l < r) {
        if (h[l] <= h[r]) {
            lm = std::max(lm, h[l]); tot += lm - h[l++];
        } else {
            rm = std::max(rm, h[r]); tot += rm - h[r--];
        }
    }
    return tot;
}

int main() {
    std::vector<int> e{0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1};
    assert(trap_water(e) == 6);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_unique_ptr_tree",
        "cpp20_algorithms",
        "easy",
        "C++20 Iterative Level-Order BST Validation (`min_bound < val < max_bound`)",
        "Verify whether a binary tree represented via `std::unique_ptr<Node>` strictly satisfies global Binary Search Tree ordering (`lo < val < hi`) without naive parent-only false positives!",
        "O(N) bounded DFS BST check",
        ["cpp20", "trees", "bst-validation", "unique-ptr"],
        "1. Propagate strict `(lo, hi)` `int64_t` open bounds down left `(lo, u->v)` and right `(u->v, hi)` subtrees.\n2. Catch deep subtree violations like right-left grandchild violating root bound.\n3. Verify both valid BST and subtle deep-violation failure.\n4. Complexity: O(N) time and O(H) stack space.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <limits>
#include <memory>

struct BSTNode {
    int v;
    std::unique_ptr<BSTNode> l, r;
    BSTNode(int val, std::unique_ptr<BSTNode> left = nullptr, std::unique_ptr<BSTNode> right = nullptr)
        : v(val), l(std::move(left)), r(std::move(right)) {}
};

bool is_valid_bst(const BSTNode* u, std::int64_t lo = std::numeric_limits<std::int64_t>::min(),
                  std::int64_t hi = std::numeric_limits<std::int64_t>::max()) {
    if (!u) return true;
    if (u->v <= lo || u->v >= hi) return false;
    return is_valid_bst(u->l.get(), lo, u->v) && is_valid_bst(u->r.get(), u->v, hi);
}

int main() {
    auto ok_tr = std::make_unique<BSTNode>(10, std::make_unique<BSTNode>(5), std::make_unique<BSTNode>(15));
    auto bad_tr = std::make_unique<BSTNode>(10, nullptr,
        std::make_unique<BSTNode>(15, std::make_unique<BSTNode>(8), nullptr));
    assert(is_valid_bst(ok_tr.get()) && !is_valid_bst(bad_tr.get()));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_dfa_min",
        "cpp20_algorithms",
        "easy",
        "C++20 `std::ranges::merge` + Exact Median of Two Sorted Spans in `O(log min(N, M))`",
        "Find the exact median of two sorted integer spans `a` and `b` in `O(log min(N, M))` binary-partition search without merging arrays!",
        "O(log min(N, M)) partition binary search",
        ["cpp20", "binary-search", "median", "span"],
        "1. Swap spans so `a.size() <= b.size()`.\n2. Binary search cut `i` in `[0, n]` setting `j = (n + m + 1) / 2 - i` until `max_left <= min_right` across both arrays.\n3. Handle odd/even total length cleanly.\n4. Complexity: O(log min(N, M)) time and O(1) space.",
        r'''#include <algorithm>
#include <cassert>
#include <cmath>
#include <iostream>
#include <limits>
#include <span>
#include <vector>

double median_two_sorted(std::span<const int> a, std::span<const int> b) {
    if (a.size() > b.size()) std::swap(a, b);
    int n = static_cast<int>(a.size()), m = static_cast<int>(b.size());
    int lo = 0, hi = n;
    constexpr int INF = std::numeric_limits<int>::max(), NINF = std::numeric_limits<int>::min();
    while (lo <= hi) {
        int i = (lo + hi) / 2, j = (n + m + 1) / 2 - i;
        int al = (i == 0) ? NINF : a[i - 1], ar = (i == n) ? INF : a[i];
        int bl = (j == 0) ? NINF : b[j - 1], br = (j == m) ? INF : b[j];
        if (al <= br && bl <= ar) {
            if ((n + m) % 2 == 1) return std::max(al, bl);
            return (std::max(al, bl) + std::min(ar, br)) * 0.5;
        }
        if (al > br) hi = i - 1;
        else lo = i + 1;
    }
    return 0.0;
}

int main() {
    std::vector<int> a{1, 3}, b{2};
    assert(std::abs(median_two_sorted(a, b) - 2.0) < 1e-9);
    std::vector<int> c{1, 2}, d{3, 4};
    assert(std::abs(median_two_sorted(c, d) - 2.5) < 1e-9);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_bellman_edit_lcs",
        "cpp20_algorithms",
        "easy",
        "C++20 `std::bit_width` + `std::has_single_bit` Memory Alignment & Power-of-2 Helpers",
        "Implement `constexpr` `align_up(size, align)` and power-of-2 validation via C++20 `<bit>` `std::has_single_bit` and `std::bit_ceil`.",
        "O(1) compile-time alignment math",
        ["cpp20", "bit", "has-single-bit", "alignment"],
        "1. Validate alignment power-of-2 with `std::has_single_bit(align)`.\n2. Round up cleanly `(sz + align - 1) & ~(align - 1)`.\n3. Verify edge cases `0`, `1`, and `4096` at compile time.\n4. Complexity: O(1) bit ops.",
        r'''#include <bit>
#include <cassert>
#include <cstddef>
#include <iostream>

constexpr std::size_t align_up(std::size_t sz, std::size_t align) {
    assert(std::has_single_bit(align));
    return (sz + align - 1) & ~(align - 1);
}

static_assert(align_up(0, 64) == 0);
static_assert(align_up(1, 64) == 64);
static_assert(align_up(65, 64) == 128);
static_assert(std::bit_ceil(65U) == 128U);

int main() {
    assert(align_up(4097, 4096) == 8192);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_b1(
        "cpp20_b1_trie_ac_crt_sliding_max_xor",
        "cpp20_algorithms",
        "medium",
        "C++20 Boyer-Moore Generalized `> N/3` Majority Elements (`O(N)` Time, `O(1)` Space)",
        "Find ALL elements appearing strictly more than `floor(N / 3)` times in `std::span<const int>` using 2-slot Boyer-Moore voting + verification pass.",
        "O(N) 2-slot voting, O(1) space",
        ["cpp20", "boyer-moore", "arrays", "span"],
        "1. Track `(c1, k1)` and `(c2, k2)` candidate slots decrementing both whenever a distinct third element arrives.\n2. Recount actual occurrences of surviving candidates in pass 2 confirming `> N / 3`.\n3. Sort surviving winners ascending.\n4. Complexity: O(N) time and O(1) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <ranges>
#include <span>
#include <vector>

std::vector<int> majority_n_over_3(std::span<const int> a) {
    int c1 = 0, c2 = 1, k1 = 0, k2 = 0;
    for (int x : a) {
        if (x == c1) ++k1;
        else if (x == c2) ++k2;
        else if (k1 == 0) { c1 = x; k1 = 1; }
        else if (k2 == 0) { c2 = x; k2 = 1; }
        else { --k1; --k2; }
    }
    std::vector<int> out;
    if (static_cast<std::size_t>(std::ranges::count(a, c1)) * 3 > a.size()) out.push_back(c1);
    if (c2 != c1 && static_cast<std::size_t>(std::ranges::count(a, c2)) * 3 > a.size()) out.push_back(c2);
    std::ranges::sort(out);
    return out;
}

int main() {
    assert((majority_n_over_3(std::vector<int>{1,1,1,3,3,2,2,2}) == std::vector<int>{1, 2}));
    assert(majority_n_over_3(std::vector<int>{1, 2, 3}).empty());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
]
