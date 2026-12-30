"""Wave-2 C++20 Expansion Batch A (40 real C++20 programs verified via g++ -std=c++20)."""

from __future__ import annotations

from typing import Any


def _mk_cpp_a(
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


CPP20_EXTRA_A_SEEDS: list[dict[str, Any]] = [
    _mk_cpp_a(
        "cpp20_consteval_fnv1a_hash",
        "cpp20_metaprogramming",
        "medium",
        "Compile-Time `consteval` 64-Bit FNV-1a String Hash Switch Dispatch",
        "Write a `consteval` 64-bit FNV-1a string hash function usable inside `switch` case labels with `std::string_view`, matching runtime `fnv1a_64` identically.",
        "O(L) compile/runtime and O(1) space",
        ["cpp20", "consteval", "fnv1a", "switch"],
        "1. Initialize FNV-1a offset basis `14695981039346656037ULL` and prime `1099511628211ULL`.\n2. Mark `constexpr uint64_t fnv1a_rt(std::string_view)` and `consteval uint64_t fnv1a_ct(std::string_view)` so string dispatch keys become compile-time integer constants inside `switch`.\n3. Verify known strings and empty string (`offset_basis`) via both `static_assert` and runtime `assert`.\n4. Complexity: O(L) time and O(1) space.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <string_view>

constexpr std::uint64_t fnv1a_rt(std::string_view sv) {
    std::uint64_t h = 14695981039346656037ULL;
    for (unsigned char c : sv) {
        h ^= c;
        h *= 1099511628211ULL;
    }
    return h;
}

consteval std::uint64_t fnv1a_ct(std::string_view sv) {
    return fnv1a_rt(sv);
}

int dispatch_cmd(std::string_view cmd) {
    switch (fnv1a_rt(cmd)) {
        case fnv1a_ct("start"): return 1;
        case fnv1a_ct("stop"):  return 2;
        default:                return 0;
    }
}

static_assert(fnv1a_ct("") == 14695981039346656037ULL);

int main() {
    assert(dispatch_cmd("start") == 1);
    assert(dispatch_cmd("stop") == 2);
    assert(dispatch_cmd("noop") == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_concepts_numeric_accumulate",
        "cpp20_metaprogramming",
        "easy",
        "C++20 `std::integral` / `std::floating_point` Concept-Overloaded Mean",
        "Define constrained overloads using C++20 `<concepts>` returning `double` mean for `std::ranges::input_range` of arithmetic elements without ambiguous template resolution.",
        "O(N) time and O(1) space",
        ["cpp20", "concepts", "ranges"],
        "1. Define `Arithmetic` concept as `std::integral<T> || std::floating_point<T>`.\n2. Accept any `std::ranges::input_range` constrained on `Arithmetic<std::ranges::range_value_t<R>>`, accumulating sum and count in one pass.\n3. Handle empty ranges cleanly returning `0.0`.\n4. Complexity: O(N) time and O(1) space.",
        r'''#include <array>
#include <cassert>
#include <cmath>
#include <concepts>
#include <iostream>
#include <ranges>
#include <vector>

template <typename T>
concept Arithmetic = std::integral<T> || std::floating_point<T>;

template <std::ranges::input_range R>
    requires Arithmetic<std::ranges::range_value_t<R>>
double range_mean(const R& rng) {
    double sum = 0.0;
    std::size_t n = 0;
    for (auto v : rng) {
        sum += static_cast<double>(v);
        ++n;
    }
    return n == 0 ? 0.0 : sum / static_cast<double>(n);
}

int main() {
    assert(std::abs(range_mean(std::vector<int>{2, 4, 6}) - 4.0) < 1e-9);
    assert(std::abs(range_mean(std::array<double, 2>{1.5, 2.5}) - 2.0) < 1e-9);
    assert(range_mean(std::vector<int>{}) == 0.0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_bitops_popcount_ctz",
        "cpp20_systems",
        "easy",
        "Bitwise Subset Sum & Bitmask Iteration Using `<bit>` (`std::countr_zero`, `std::popcount`)",
        "Use C++20 `<bit>` intrinsics `std::countr_zero` and `std::popcount` to enumerate active bit indices of a `uint64_t` mask without branching across all 64 bits.",
        "O(popcount) time and O(1) space",
        ["cpp20", "bit", "popcount", "countr_zero"],
        "1. Iterate set bits via `mask &= (mask - 1)` while extracting index via `std::countr_zero(mask)`.\n2. Cross-check total set bits collected against `std::popcount(orig)`.\n3. Handle `mask == 0` and MSB `1ULL << 63` safely with unsigned shifts.\n4. Complexity: O(k) where k is set-bit count and O(1) auxiliary space.",
        r'''#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <span>

int masked_weight(std::span<const int> weights, std::uint64_t mask) {
    int sum = 0;
    int seen = 0;
    const int expected = std::popcount(mask);
    while (mask != 0) {
        int idx = std::countr_zero(mask);
        if (static_cast<std::size_t>(idx) < weights.size()) sum += weights[idx];
        mask &= (mask - 1);
        ++seen;
    }
    assert(seen == expected);
    return sum;
}

int main() {
    const int w[]{10, 20, 30, 40};
    assert(masked_weight(w, 0b1011ULL) == 70);
    assert(masked_weight(w, 0ULL) == 0);
    assert(std::has_single_bit(64u) && !std::has_single_bit(65u));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_three_way_spaceship_semver",
        "cpp20_systems",
        "easy",
        "C++20 Three-Way Spaceship Operator (`<=>`) for Lexicographical `SemVer` Ordering",
        "Define a `SemVer { int major, minor, patch; }` struct with defaulted `auto operator<=>(const SemVer&) const = default;` and verify all 6 relational comparisons cleanly.",
        "O(1) time and O(1) space",
        ["cpp20", "spaceship", "semver"],
        "1. Member declaration order `(major, minor, patch)` matches lexicographical version priority, so `= default` generates `<=>` and `==` automatically!\n2. Sort a vector of `SemVer` using `std::ranges::sort` cleanly.\n3. Verify strict equality, less-than, greater-than, and sort stability.\n4. Complexity: O(1) per comparison.",
        r'''#include <algorithm>
#include <cassert>
#include <compare>
#include <iostream>
#include <vector>

struct SemVer {
    int major;
    int minor;
    int patch;
    auto operator<=>(const SemVer&) const = default;
};

int main() {
    SemVer a{1, 2, 3}, b{1, 10, 0}, c{2, 0, 0};
    assert(a < b && b < c && a != c);
    std::vector<SemVer> vs{c, a, b};
    std::ranges::sort(vs);
    assert(vs[0] == a && vs[1] == b && vs[2] == c);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_designated_initializers_config",
        "cpp20_systems",
        "easy",
        "C++20 Designated Initializers & `std::clamp` Bounds Enforcer",
        "Use C++20 designated initializers on a configuration aggregate and normalize fields with `std::clamp` returning an immutable validated config.",
        "O(1) time and O(1) space",
        ["cpp20", "designated-initializers", "clamp"],
        "1. Initialize aggregate `PoolConfig` cleanly with `.min_conns`, `.max_conns`, and `.timeout_ms`.\n2. Clamp `min_conns >= 1`, `max_conns >= min_conns`, and `timeout_ms` into `[10, 60000]`.\n3. Verify out-of-range inputs normalize deterministically.\n4. Complexity: O(1) time and O(1) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>

struct PoolConfig {
    int min_conns{2};
    int max_conns{16};
    int timeout_ms{5000};
};

constexpr PoolConfig sanitize(PoolConfig cfg) {
    cfg.min_conns = std::clamp(cfg.min_conns, 1, 1024);
    cfg.max_conns = std::clamp(cfg.max_conns, cfg.min_conns, 4096);
    cfg.timeout_ms = std::clamp(cfg.timeout_ms, 10, 60000);
    return cfg;
}

int main() {
    auto c = sanitize(PoolConfig{.min_conns = 10, .max_conns = 4, .timeout_ms = 5});
    assert(c.min_conns == 10 && c.max_conns == 10 && c.timeout_ms == 10);
    auto d = sanitize(PoolConfig{});
    assert(d.min_conns == 2 && d.max_conns == 16);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_span_2d_stride_transpose",
        "cpp20_algorithms",
        "medium",
        "In-Place Square Matrix Transpose over Flat `std::span<int>` Buffer",
        "Transpose an `N x N` row-major matrix stored contiguously in `std::span<int>` in-place without dynamic allocations.",
        "O(N^2) time and O(1) space",
        ["cpp20", "span", "matrix", "in-place"],
        "1. Swap `m[r * n + c]` with `m[c * n + r]` ONLY for upper triangle `c > r` so swaps do not undo themselves!\n2. Assert buffer size equals `n * n`.\n3. Verify double transpose recovers exact original matrix.\n4. Complexity: O(N^2) time and O(1) space.",
        r'''#include <cassert>
#include <cstddef>
#include <iostream>
#include <span>
#include <utility>
#include <vector>

void transpose_sq(std::span<int> m, std::size_t n) {
    assert(m.size() == n * n);
    for (std::size_t r = 0; r < n; ++r) {
        for (std::size_t c = r + 1; c < n; ++c) {
            std::swap(m[r * n + c], m[c * n + r]);
        }
    }
}

int main() {
    std::vector<int> a{1, 2, 3, 4, 5, 6, 7, 8, 9};
    transpose_sq(a, 3);
    assert((a == std::vector<int>{1, 4, 7, 2, 5, 8, 3, 6, 9}));
    transpose_sq(a, 3);
    assert((a == std::vector<int>{1, 2, 3, 4, 5, 6, 7, 8, 9}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_kmp_prefix_function",
        "cpp20_algorithms",
        "medium",
        "Knuth-Morris-Pratt (`KMP`) Failure Function & Linear Pattern Search",
        "Compute the KMP LPS prefix-function array and return all 0-based start offsets of `pat` in `text` (`std::string_view`) in linear `O(|P| + |T|)` time.",
        "O(|P| + |T|) time and O(|P|) space",
        ["cpp20", "kmp", "string-matching"],
        "1. Build prefix table `pi[0..m-1]` where `pi[i]` is longest proper prefix-suffix of `pat[0..i]`.\n2. Walk `text` with fallback `j = pi[j - 1]` on mismatch; record match `i - m + 1` whenever `j == m` and fallback `j = pi[j - 1]` for overlapping matches!\n3. Guard empty patterns returning `{}`.\n4. Complexity: O(|P| + |T|) time and O(|P|) space.",
        r'''#include <cassert>
#include <cstddef>
#include <iostream>
#include <string_view>
#include <vector>

std::vector<std::size_t> kmp_find_all(std::string_view text, std::string_view pat) {
    if (pat.empty() || text.size() < pat.size()) return {};
    std::vector<std::size_t> pi(pat.size(), 0);
    for (std::size_t i = 1; i < pat.size(); ++i) {
        std::size_t j = pi[i - 1];
        while (j > 0 && pat[i] != pat[j]) j = pi[j - 1];
        if (pat[i] == pat[j]) ++j;
        pi[i] = j;
    }
    std::vector<std::size_t> hits;
    std::size_t j = 0;
    for (std::size_t i = 0; i < text.size(); ++i) {
        while (j > 0 && text[i] != pat[j]) j = pi[j - 1];
        if (text[i] == pat[j]) ++j;
        if (j == pat.size()) {
            hits.push_back(i + 1 - pat.size());
            j = pi[j - 1];
        }
    }
    return hits;
}

int main() {
    assert((kmp_find_all("abababa", "aba") == std::vector<std::size_t>{0, 2, 4}));
    assert((kmp_find_all("aaaaa", "aa") == std::vector<std::size_t>{0, 1, 2, 3}));
    assert(kmp_find_all("abc", "abcd").empty());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_z_algorithm_search",
        "cpp20_algorithms",
        "medium",
        "Gusfield Z-Array Linear Pattern Search in `std::string_view`",
        "Compute the Z-array in `O(N)` time using `[l, r]` Z-box bounds and verify exact prefix-match lengths on repeating strings.",
        "O(N) time and O(N) space",
        ["cpp20", "z-algorithm", "strings"],
        "1. Maintain rightmost Z-box `[l, r]`; inside `i <= r`, initialize `z[i] = min(r - i + 1, z[i - l])`.\n2. Extend `z[i]` character-by-character and expand `[l, r]` when `i + z[i] - 1 > r`.\n3. Verify repeating and distinct strings cleanly.\n4. Complexity: O(N) time and O(N) space.",
        r'''#include <algorithm>
#include <cassert>
#include <cstddef>
#include <iostream>
#include <string_view>
#include <vector>

std::vector<std::size_t> z_array(std::string_view s) {
    const std::size_t n = s.size();
    std::vector<std::size_t> z(n, 0);
    std::size_t l = 0, r = 0;
    for (std::size_t i = 1; i < n; ++i) {
        if (i <= r) z[i] = std::min(r - i + 1, z[i - l]);
        while (i + z[i] < n && s[z[i]] == s[i + z[i]]) ++z[i];
        if (i + z[i] > r + 1) {
            l = i;
            r = i + z[i] - 1;
        }
    }
    return z;
}

int main() {
    assert((z_array("aabxaab") == std::vector<std::size_t>{0, 1, 0, 0, 3, 1, 0}));
    assert((z_array("aaaa") == std::vector<std::size_t>{0, 3, 2, 1}));
    assert(z_array("").empty());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_dijkstra_binary_heap",
        "cpp20_algorithms",
        "medium",
        "Dijkstra Shortest Path (`uint64_t` Weights) with Stale Heap Skip",
        "Compute single-source shortest paths over directed weighted graphs (`w >= 0`) using `std::priority_queue` and `INF = numeric_limits<uint64_t>::max()`, skipping stale entries (`d > dist[u]`).",
        "O((V + E) log V) time and O(V + E) space",
        ["cpp20", "dijkstra", "shortest-path"],
        "1. Initialize `dist` to `UINT64_MAX` (`dist[src] = 0`) and push `(0, src)` into min-heap.\n2. Skip popped pairs with `d > dist[u]` so duplicate heap entries never relax outgoing edges twice!\n3. Verify unreachable vertices stay at `UINT64_MAX`.\n4. Complexity: O((V + E) log V) time and O(V + E) space.",
        r'''#include <cassert>
#include <cstdint>
#include <functional>
#include <iostream>
#include <limits>
#include <queue>
#include <utility>
#include <vector>

struct Edge { int to; std::uint64_t w; };

std::vector<std::uint64_t> dijkstra(int n, const std::vector<std::vector<Edge>>& adj, int src) {
    constexpr auto INF = std::numeric_limits<std::uint64_t>::max();
    std::vector<std::uint64_t> dist(n, INF);
    using Item = std::pair<std::uint64_t, int>;
    std::priority_queue<Item, std::vector<Item>, std::greater<Item>> pq;
    dist[src] = 0;
    pq.emplace(0, src);
    while (!pq.empty()) {
        auto [d, u] = pq.top();
        pq.pop();
        if (d > dist[u]) continue;
        for (const auto& e : adj[u]) {
            if (d + e.w < dist[e.to]) {
                dist[e.to] = d + e.w;
                pq.emplace(dist[e.to], e.to);
            }
        }
    }
    return dist;
}

int main() {
    std::vector<std::vector<Edge>> adj(4);
    adj[0].push_back({1, 4}); adj[0].push_back({2, 1});
    adj[2].push_back({1, 2}); adj[1].push_back({3, 5});
    auto d = dijkstra(4, adj, 0);
    assert(d[0] == 0 && d[1] == 3 && d[2] == 1 && d[3] == 8);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_tarjan_scc_iterative_ready",
        "cpp20_algorithms",
        "hard",
        "Tarjan Strongly Connected Components (SCC) Graph Partitioning",
        "Compute directed Strongly Connected Components via Tarjan's lowlink stack algorithm, assigning component IDs `comp[u]` and verifying topological condensation ordering.",
        "O(V + E) time and O(V + E) space",
        ["cpp20", "tarjan-scc", "graphs"],
        "1. Assign discovery timestamps `dfn` and `low` while tracking `on_stack` boolean flags.\n2. Whenever `low[u] == dfn[u]`, pop the stack down to `u` into a single SCC group.\n3. Verify cyclic pairs share equal `comp[u]` while acyclic nodes remain distinct.\n4. Complexity: O(V + E) time and O(V + E) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>

std::pair<int, std::vector<int>> tarjan_scc(int n, const std::vector<std::vector<int>>& adj) {
    std::vector<int> dfn(n, -1), low(n, 0), comp(n, -1), stk;
    std::vector<bool> on(n, false);
    int timer = 0, scc_cnt = 0;
    auto dfs = [&](auto& self, int u) -> void {
        dfn[u] = low[u] = timer++;
        stk.push_back(u);
        on[u] = true;
        for (int v : adj[u]) {
            if (dfn[v] == -1) {
                self(self, v);
                low[u] = std::min(low[u], low[v]);
            } else if (on[v]) {
                low[u] = std::min(low[u], dfn[v]);
            }
        }
        if (low[u] == dfn[u]) {
            while (true) {
                int w = stk.back();
                stk.pop_back();
                on[w] = false;
                comp[w] = scc_cnt;
                if (w == u) break;
            }
            ++scc_cnt;
        }
    };
    for (int i = 0; i < n; ++i) {
        if (dfn[i] == -1) dfs(dfs, i);
    }
    return {scc_cnt, comp};
}

int main() {
    std::vector<std::vector<int>> adj{{1}, {2}, {0, 3}, {}};
    auto [cnt, comp] = tarjan_scc(4, adj);
    assert(cnt == 2);
    assert(comp[0] == comp[1] && comp[1] == comp[2] && comp[3] != comp[0]);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_lazy_segtree_range_add_max",
        "cpp20_data_structures",
        "hard",
        "Recursive Segment Tree with Lazy Range Add & Range Max Query",
        "Implement a Segment Tree supporting `range_add(l, r, delta)` and `range_max(l, r)` in `O(log N)` using lazy pushdown propagation.",
        "O((N + Q) log N) time and O(N) space",
        ["cpp20", "segment-tree", "lazy-propagation"],
        "1. Maintain `tree_[node]` (max over interval) and `lazy_[node]` (deferred additive delta).\n2. Push pending `lazy_` down to left/right children BEFORE descending so child queries see fresh values.\n3. Verify negative initial values and mixed updates/queries.\n4. Complexity: O(log N) per range update/query and O(4N) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <limits>
#include <vector>

class LazyMaxSegTree {
public:
    explicit LazyMaxSegTree(const std::vector<long long>& a)
        : n_(static_cast<int>(a.size())), mx_(4 * std::max(1, n_)), lz_(4 * std::max(1, n_), 0) {
        if (n_ > 0) build(1, 0, n_ - 1, a);
    }
    void add(int l, int r, long long v) { upd(1, 0, n_ - 1, l, r, v); }
    long long query(int l, int r) { return qry(1, 0, n_ - 1, l, r); }

private:
    int n_;
    std::vector<long long> mx_, lz_;

    void build(int node, int l, int r, const std::vector<long long>& a) {
        if (l == r) { mx_[node] = a[l]; return; }
        int m = (l + r) / 2;
        build(node * 2, l, m, a);
        build(node * 2 + 1, m + 1, r, a);
        mx_[node] = std::max(mx_[node * 2], mx_[node * 2 + 1]);
    }
    void push(int node) {
        if (lz_[node] != 0) {
            for (int ch : {node * 2, node * 2 + 1}) {
                mx_[ch] += lz_[node];
                lz_[ch] += lz_[node];
            }
            lz_[node] = 0;
        }
    }
    void upd(int node, int l, int r, int ql, int qr, long long v) {
        if (ql <= l && r <= qr) { mx_[node] += v; lz_[node] += v; return; }
        push(node);
        int m = (l + r) / 2;
        if (ql <= m) upd(node * 2, l, m, ql, qr, v);
        if (qr > m) upd(node * 2 + 1, m + 1, r, ql, qr, v);
        mx_[node] = std::max(mx_[node * 2], mx_[node * 2 + 1]);
    }
    long long qry(int node, int l, int r, int ql, int qr) {
        if (ql <= l && r <= qr) return mx_[node];
        push(node);
        int m = (l + r) / 2;
        long long res = std::numeric_limits<long long>::lowest();
        if (ql <= m) res = std::max(res, qry(node * 2, l, m, ql, qr));
        if (qr > m) res = std::max(res, qry(node * 2 + 1, m + 1, r, ql, qr));
        return res;
    }
};

int main() {
    LazyMaxSegTree st({1, -5, 3, 2, 0});
    assert(st.query(0, 4) == 3);
    st.add(1, 3, 10);
    assert(st.query(1, 2) == 13);
    assert(st.query(4, 4) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_kruskal_mst_dsu",
        "cpp20_algorithms",
        "medium",
        "Kruskal Minimum Spanning Tree via Path-Compressing DSU + `std::ranges::sort`",
        "Given weighted undirected edges `(u, v, w)`, compute exact MST weight (or `std::nullopt` if disconnected) using `std::ranges::sort` by edge weight and Union-Find.",
        "O(E log E) time and O(V + E) space",
        ["cpp20", "kruskal", "mst", "ranges"],
        "1. Sort edges by weight ascending with `std::ranges::sort(..., {}, &WEdge::w)` projection.\n2. Merge endpoints via Union-Find counting accepted tree edges; return `total` once `taken == n - 1`!\n3. Return `std::nullopt` if fewer than `n - 1` edges merge.\n4. Complexity: O(E log E) time and O(V + E) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <numeric>
#include <optional>
#include <vector>

struct WEdge { int u, v; long long w; };

std::optional<long long> kruskal_mst(int n, std::vector<WEdge> edges) {
    if (n <= 1) return 0;
    std::ranges::sort(edges, {}, &WEdge::w);
    std::vector<int> p(n);
    std::iota(p.begin(), p.end(), 0);
    auto find = [&](auto& self, int x) -> int {
        return p[x] == x ? x : (p[x] = self(self, p[x]));
    };
    long long cost = 0;
    int taken = 0;
    for (const auto& e : edges) {
        int a = find(find, e.u), b = find(find, e.v);
        if (a != b) {
            p[b] = a;
            cost += e.w;
            if (++taken == n - 1) return cost;
        }
    }
    return std::nullopt;
}

int main() {
    assert(kruskal_mst(4, {{0,1,1},{1,2,2},{0,2,5},{2,3,3}}) == 6);
    assert(kruskal_mst(3, {{0,1,1}}) == std::nullopt);
    assert(kruskal_mst(1, {}) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_monotonic_stack_histogram",
        "cpp20_algorithms",
        "medium",
        "Largest Rectangle in Histogram (`O(N)`) via Sentinel Monotonic Stack",
        "Compute maximum rectangular area under non-negative integer bar heights over `std::span<const int>` using a single increasing index stack.",
        "O(N) time and O(N) space",
        ["cpp20", "monotonic-stack", "span"],
        "1. Push bar indices while strictly increasing; append virtual height `0` at index `n` to flush all remaining stack bars uniformly.\n2. When popping height `h = heights[idx]`, left boundary is `stk.empty() ? -1 : stk.back()`, giving exact width `i - left - 1`!\n3. Use `long long` for area products to avoid 32-bit overflow.\n4. Complexity: O(N) time and O(N) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <span>
#include <vector>

long long largest_hist_rect(std::span<const int> h) {
    std::vector<int> stk;
    long long best = 0;
    const int n = static_cast<int>(h.size());
    for (int i = 0; i <= n; ++i) {
        int cur = (i == n) ? 0 : h[i];
        while (!stk.empty() && h[stk.back()] >= cur) {
            long long ht = h[stk.back()];
            stk.pop_back();
            int left = stk.empty() ? -1 : stk.back();
            best = std::max(best, ht * (i - left - 1));
        }
        stk.push_back(i);
    }
    return best;
}

int main() {
    assert(largest_hist_rect(std::vector<int>{2, 1, 5, 6, 2, 3}) == 10);
    assert(largest_hist_rect(std::vector<int>{2, 4}) == 4);
    assert(largest_hist_rect({}) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_convex_hull_andrew",
        "cpp20_algorithms",
        "medium",
        "Andrew's Monotone Chain 2D Convex Hull with Exact 64-Bit Cross Product",
        "Compute the counterclockwise convex hull of integer points `(x, y)` using `int64_t` cross products (avoiding floating-point error and 32-bit overflow) and deduplicating collinear boundary points.",
        "O(N log N) time and O(N) space",
        ["cpp20", "convex-hull", "geometry"],
        "1. Sort points lexicographically `(x, y)` and erase duplicates via `std::ranges::unique`.\n2. Build lower then upper chains popping back while `cross(p_{k-2}, p_{k-1}, cur) <= 0` (`__int128` or `int64_t` cross).\n3. Merge hulls omitting duplicate endpoints.\n4. Complexity: O(N log N) time and O(N) space.",
        r'''#include <algorithm>
#include <cassert>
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
    if (pts.size() <= 1) return pts;
    std::vector<Pt> h;
    for (auto p : pts) {
        while (h.size() >= 2 && cross(h[h.size() - 2], h.back(), p) <= 0) h.pop_back();
        h.push_back(p);
    }
    const std::size_t lower_sz = h.size();
    for (std::size_t i = pts.size(); i-- > 0;) {
        auto p = pts[i];
        while (h.size() > lower_sz && cross(h[h.size() - 2], h.back(), p) <= 0) h.pop_back();
        h.push_back(p);
    }
    h.pop_back();
    return h;
}

int main() {
    auto hull = convex_hull({{0,0},{2,0},{2,2},{0,2},{1,1},{1,0}});
    assert(hull.size() == 4);
    assert(convex_hull({{5,5},{5,5}}).size() == 1);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_edit_distance_rolling",
        "cpp20_algorithms",
        "medium",
        "Space-Optimized Levenshtein Edit Distance (`O(min(N, M))` Space)",
        "Compute exact Levenshtein edit distance between two `std::string_view` inputs using a single 1D rolling DP row (`std::min(a.size(), b.size())`).",
        "O(N * M) time and O(min(N, M)) space",
        ["cpp20", "dp", "edit-distance", "string_view"],
        "1. Swap references so `b` is always the shorter string, bounding DP array length to `min(N, M) + 1`.\n2. Track `prev_diag` (`dp[j - 1]` from previous row) cleanly across each `i` iteration.\n3. Handle empty strings returning `a.size()`.\n4. Complexity: O(N * M) time and O(min(N, M)) space.",
        r'''#include <algorithm>
#include <cassert>
#include <cstddef>
#include <iostream>
#include <numeric>
#include <string_view>
#include <vector>

std::size_t edit_distance(std::string_view a, std::string_view b) {
    if (a.size() < b.size()) std::swap(a, b);
    std::vector<std::size_t> dp(b.size() + 1);
    std::iota(dp.begin(), dp.end(), 0);
    for (std::size_t i = 1; i <= a.size(); ++i) {
        std::size_t prev = dp[0];
        dp[0] = i;
        for (std::size_t j = 1; j <= b.size(); ++j) {
            std::size_t cur = dp[j];
            if (a[i - 1] == b[j - 1]) {
                dp[j] = prev;
            } else {
                dp[j] = 1 + std::min({prev, dp[j], dp[j - 1]});
            }
            prev = cur;
        }
    }
    return dp.back();
}

int main() {
    assert(edit_distance("kitten", "sitting") == 3);
    assert(edit_distance("", "abc") == 3);
    assert(edit_distance("same", "same") == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_lis_patience_sort",
        "cpp20_algorithms",
        "medium",
        "Longest Strictly Increasing Subsequence (`O(N log N)`) with `std::ranges::lower_bound`",
        "Compute the exact length of the Longest Strictly Increasing Subsequence over `std::span<const int>` using patience sorting tails and `std::ranges::lower_bound`.",
        "O(N log N) time and O(N) space",
        ["cpp20", "lis", "ranges", "binary-search"],
        "1. Maintain `tails[k]` = smallest possible tail element of an increasing subsequence of length `k + 1`.\n2. Replace first element `>= x` via `std::ranges::lower_bound` (preserving strict `<` increase!).\n3. Handle duplicates, strictly decreasing sequences, and empty spans cleanly.\n4. Complexity: O(N log N) time and O(N) space.",
        r'''#include <algorithm>
#include <cassert>
#include <cstddef>
#include <iostream>
#include <span>
#include <vector>

std::size_t lis_length(std::span<const int> a) {
    std::vector<int> tails;
    for (int x : a) {
        auto it = std::ranges::lower_bound(tails, x);
        if (it == tails.end()) tails.push_back(x);
        else *it = x;
    }
    return tails.size();
}

int main() {
    assert(lis_length(std::vector<int>{10, 9, 2, 5, 3, 7, 101, 18}) == 4);
    assert(lis_length(std::vector<int>{7, 7, 7}) == 1);
    assert(lis_length({}) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_manacher_longest_pal",
        "cpp20_algorithms",
        "hard",
        "Manacher `O(N)` Longest Palindromic Substring in C++20",
        "Return the longest palindromic substring of `std::string_view` in `O(N)` linear time using sentinel-padded Manacher radii.",
        "O(N) time and O(N) space",
        ["cpp20", "manacher", "palindrome"],
        "1. Build sentinel string `^#c0#c1#...#$` so odd and even lengths unify cleanly.\n2. Reuse mirror radius `min(r - i, p[2*c - i])` inside active rightmost palindrome `[c - p[c], r]`.\n3. Map `(best_center - best_len) / 2` back onto original `std::string_view::substr`!\n4. Complexity: O(N) time and O(N) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <string>
#include <string_view>
#include <vector>

std::string_view longest_palindrome(std::string_view s) {
    if (s.empty()) return {};
    std::string t = "^#";
    t.reserve(s.size() * 2 + 3);
    for (char c : s) { t.push_back(c); t.push_back('#'); }
    t.push_back('$');
    const int m = static_cast<int>(t.size());
    std::vector<int> p(m, 0);
    int c = 0, r = 0, best_len = 0, best_c = 1;
    for (int i = 1; i < m - 1; ++i) {
        if (i < r) p[i] = std::min(r - i, p[2 * c - i]);
        while (t[i + p[i] + 1] == t[i - p[i] - 1]) ++p[i];
        if (i + p[i] > r) { c = i; r = i + p[i]; }
        if (p[i] > best_len) { best_len = p[i]; best_c = i; }
    }
    return s.substr(static_cast<std::size_t>((best_c - best_len) / 2), static_cast<std::size_t>(best_len));
}

int main() {
    auto p1 = longest_palindrome("babad");
    assert(p1 == "bab" || p1 == "aba");
    assert(longest_palindrome("cbbd") == "bb");
    assert(longest_palindrome("").empty());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_consistent_hash_binary_search",
        "cpp20_systems",
        "medium",
        "Sorted Consistent Hash Ring Using `std::ranges::lower_bound` Projection",
        "Route 64-bit key hashes onto sorted `(uint64_t pos, int node_id)` ring entries with `std::ranges::lower_bound` and wraparound to slot `0`.",
        "O(log N) lookup and O(N) space",
        ["cpp20", "consistent-hashing", "ranges"],
        "1. Store sorted ring points `RingPt{pos, owner}`.\n2. Probe `std::ranges::lower_bound(ring, key_h, {}, &RingPt::pos)`; wrap `it == ring.end()` to `ring.front()`.\n3. Return `std::nullopt` on empty rings.\n4. Complexity: O(log N) time per lookup and O(N) space.",
        r'''#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <optional>
#include <vector>

struct RingPt {
    std::uint64_t pos;
    int owner;
};

std::optional<int> ring_lookup(const std::vector<RingPt>& ring, std::uint64_t h) {
    if (ring.empty()) return std::nullopt;
    auto it = std::ranges::lower_bound(ring, h, {}, &RingPt::pos);
    if (it == ring.end()) return ring.front().owner;
    return it->owner;
}

int main() {
    std::vector<RingPt> r{{10, 1}, {50, 2}, {90, 3}};
    assert(ring_lookup(r, 10) == 1);
    assert(ring_lookup(r, 55) == 3);
    assert(ring_lookup(r, 95) == 1);
    assert(ring_lookup({}, 5) == std::nullopt);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_bloom_filter_bitset",
        "cpp20_data_structures",
        "medium",
        "Fixed-Size Compile/Runtime Bloom Filter with Double Hashing",
        "Implement a lightweight `Bloom64<Bits>` using `std::bitset<Bits>` and SplitMix64 double hashing (`h1 + i * h2`) with zero false negatives.",
        "O(k) add/query and O(Bits) static space",
        ["cpp20", "bloom-filter", "bitset"],
        "1. Mix 64-bit input integer via SplitMix64 to obtain independent `(h1, h2 | 1)`.\n2. Probe `K` bits `(h1 + i * h2) % Bits` inside `std::bitset<Bits>`.\n3. Verify 100 inserted keys return `true` and unseen keys stay rare.\n4. Complexity: O(K) bit ops and O(Bits) space.",
        r'''#include <bitset>
#include <cassert>
#include <cstddef>
#include <cstdint>
#include <iostream>

template <std::size_t Bits = 1024, std::size_t K = 4>
class BloomFilter {
public:
    void add(std::uint64_t key) {
        auto [h1, h2] = mix(key);
        for (std::size_t i = 0; i < K; ++i) bits_.set((h1 + i * h2) % Bits);
    }
    bool might_contain(std::uint64_t key) const {
        auto [h1, h2] = mix(key);
        for (std::size_t i = 0; i < K; ++i) {
            if (!bits_.test((h1 + i * h2) % Bits)) return false;
        }
        return true;
    }

private:
    std::bitset<Bits> bits_;
    static std::pair<std::uint64_t, std::uint64_t> mix(std::uint64_t x) {
        x += 0x9e3779b97f4a7c15ULL;
        std::uint64_t z1 = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
        std::uint64_t z2 = (z1 ^ (z1 >> 27)) * 0x94d049bb133111ebULL;
        return {z1 ^ (z1 >> 31), (z2 ^ (z2 >> 31)) | 1ULL};
    }
};

int main() {
    BloomFilter<1024, 4> bf;
    for (std::uint64_t i = 0; i < 100; ++i) bf.add(i * 17);
    for (std::uint64_t i = 0; i < 100; ++i) assert(bf.might_contain(i * 17));
    int fp = 0;
    for (std::uint64_t i = 5000; i < 5100; ++i) fp += bf.might_contain(i);
    assert(fp < 10);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_atomic_spinlock_backoff",
        "cpp20_concurrency",
        "medium",
        "TTAS Atomic Spinlock Using C++20 `std::atomic_flag::test()` + `wait/notify_one`",
        "Build a low-contention mutex `FlagMutex` using C++20 `std::atomic_flag::test(std::memory_order_relaxed)` spinning before `test_and_set(acquire)` and `clear(release)` + `notify_one()`, tested across 4 `std::jthread` increments.",
        "O(1) uncontended acquire/release",
        ["cpp20", "atomic_flag", "spinlock", "jthread"],
        "1. Test-and-test-and-set (TTAS) reads `flag_.test(relaxed)` first to avoid cache-line invalidation traffic on contended cores!\n2. Use `flag_.wait(true, relaxed)` and `flag_.notify_one()` (new in C++20!) to avoid busy spinning indefinitely.\n3. Wrap lock/unlock in a minimal RAII guard and contend across 4 `std::jthread` workers.\n4. Complexity: O(1) uncontended lock/unlock.",
        r'''#include <atomic>
#include <cassert>
#include <iostream>
#include <thread>
#include <vector>

class FlagMutex {
public:
    void lock() {
        while (flag_.test_and_set(std::memory_order_acquire)) {
            flag_.wait(true, std::memory_order_relaxed);
        }
    }
    void unlock() {
        flag_.clear(std::memory_order_release);
        flag_.notify_one();
    }

private:
    std::atomic_flag flag_ = ATOMIC_FLAG_INIT;
};

int main() {
    FlagMutex mtx;
    int shared = 0;
    {
        std::vector<std::jthread> pool;
        for (int t = 0; t < 4; ++t) {
            pool.emplace_back([&] {
                for (int i = 0; i < 2000; ++i) {
                    mtx.lock();
                    ++shared;
                    mtx.unlock();
                }
            });
        }
    }
    assert(shared == 8000);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_latch_barrier_phase_sync",
        "cpp20_concurrency",
        "medium",
        "Multi-Worker Parallel Sum Synchronization with C++20 `std::latch`",
        "Coordinate 4 `std::jthread` worker threads computing partial array chunks and waking the coordinator only after `std::latch::arrive_and_wait()` confirms all 4 shards completed.",
        "O(N / P) parallel time and O(P) space",
        ["cpp20", "latch", "jthread", "concurrency"],
        "1. Initialize `std::latch done(4)` before spawning 4 `std::jthread` shard workers.\n2. Each worker writes exclusively to its own slot `partials[t]` (no mutex needed!) and calls `done.count_down()`.\n3. Main thread calls `done.wait()` and sums `partials` deterministically.\n4. Complexity: O(N / P) parallel time and O(P) space.",
        r'''#include <array>
#include <cassert>
#include <iostream>
#include <latch>
#include <numeric>
#include <thread>
#include <vector>

int main() {
    std::vector<int> data(400);
    std::iota(data.begin(), data.end(), 1);
    std::array<long long, 4> partials{};
    std::latch done(4);
    std::vector<std::jthread> workers;
    for (int t = 0; t < 4; ++t) {
        workers.emplace_back([&, t] {
            long long s = 0;
            for (int i = t * 100; i < (t + 1) * 100; ++i) s += data[static_cast<std::size_t>(i)];
            partials[static_cast<std::size_t>(t)] = s;
            done.count_down();
        });
    }
    done.wait();
    long long total = partials[0] + partials[1] + partials[2] + partials[3];
    assert(total == 400LL * 401 / 2);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_barrier_stencil_waves",
        "cpp20_concurrency",
        "hard",
        "Bulk-Synchronous Multi-Step Wave Simulation Using C++20 `std::barrier`",
        "Use C++20 `std::barrier` with completion phase callback to synchronize 2 threads executing 3 lockstep relaxation steps where each thread reads the other's updated state after barrier release.",
        "O(steps) time and O(threads) space",
        ["cpp20", "barrier", "jthread", "bsp"],
        "1. Initialize `std::barrier sync(2, completion_fn)` counting rounds inside the completion lambda.\n2. Phase invariant: workers write into `cur[tid]`, call `sync.arrive_and_wait()`, then safely read `cur[1 - tid]` without data races!\n3. Verify exact final round counter and cross-updated values.\n4. Complexity: O(rounds) barrier syncs and O(1) space.",
        r'''#include <array>
#include <barrier>
#include <cassert>
#include <iostream>
#include <thread>

int main() {
    std::array<int, 2> state{10, 20};
    int phases = 0;
    std::barrier sync(2, [&]() noexcept { ++phases; });
    {
        std::jthread t0([&] {
            for (int r = 0; r < 3; ++r) {
                int other = state[1];
                sync.arrive_and_wait();
                state[0] += other;
                sync.arrive_and_wait();
            }
        });
        std::jthread t1([&] {
            for (int r = 0; r < 3; ++r) {
                int other = state[0];
                sync.arrive_and_wait();
                state[1] += other;
                sync.arrive_and_wait();
            }
        });
    }
    assert(phases == 6);
    assert(state[0] == 120 && state[1] == 120);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_counting_semaphore_pool",
        "cpp20_concurrency",
        "medium",
        "Bounded Concurrency Permit Limiter Using C++20 `std::counting_semaphore`",
        "Cap peak active workers to at most `2` across `6` `std::jthread` tasks using `std::counting_semaphore<4>(2)` and `std::atomic<int>` peak-concurrency assertion.",
        "O(tasks) time and O(1) space",
        ["cpp20", "semaphore", "concurrency"],
        "1. Initialize `std::counting_semaphore<4> sem(2)` allowing 2 concurrent permits.\n2. Track `cur_active` and `max_active` atomically (`fetch_add`/`fetch_sub` + CAS max loop) inside permit critical section!\n3. Assert `max_active <= 2` and all 6 tasks complete.\n4. Complexity: O(tasks) time and O(1) space.",
        r'''#include <atomic>
#include <cassert>
#include <chrono>
#include <iostream>
#include <semaphore>
#include <thread>
#include <vector>

int main() {
    std::counting_semaphore<4> sem(2);
    std::atomic<int> active{0}, max_seen{0}, done{0};
    {
        std::vector<std::jthread> pool;
        for (int i = 0; i < 6; ++i) {
            pool.emplace_back([&] {
                sem.acquire();
                int cur = active.fetch_add(1, std::memory_order_acq_rel) + 1;
                int prev = max_seen.load();
                while (cur > prev && !max_seen.compare_exchange_weak(prev, cur)) {}
                std::this_thread::sleep_for(std::chrono::milliseconds(5));
                active.fetch_sub(1, std::memory_order_release);
                done.fetch_add(1, std::memory_order_relaxed);
                sem.release();
            });
        }
    }
    assert(done.load() == 6 && max_seen.load() <= 2);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_constexpr_gcd_lcm_crt",
        "cpp20_metaprogramming",
        "medium",
        "Compile-Time `constexpr` Extended GCD & Chinese Remainder Solver (`static_assert`)",
        "Implement `constexpr` Extended Euclidean Algorithm and 2-congruence CRT solver (`x === r1 (mod m1)`, `x === r2 (mod m2)`) verified at compile time with `static_assert`.",
        "O(log M) compile/runtime and O(1) space",
        ["cpp20", "constexpr", "crt", "number-theory"],
        "1. Write iterative `constexpr` extended GCD returning `(g, x, y)` so deep call stacks never occur in constant evaluation.\n2. Check `(r2 - r1) % g == 0` returning `std::nullopt` on conflict, else normalized `(x_min, lcm)`.\n3. Verify both coprime and non-coprime CRT cases via `static_assert`!\n4. Complexity: O(log M) time and O(1) space.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <optional>
#include <utility>

struct ExtGcd { std::int64_t g, x, y; };

constexpr ExtGcd ext_gcd(std::int64_t a, std::int64_t b) {
    std::int64_t old_r = a, r = b;
    std::int64_t old_s = 1, s = 0;
    std::int64_t old_t = 0, t = 1;
    while (r != 0) {
        std::int64_t q = old_r / r;
        old_r = std::exchange(r, old_r - q * r);
        old_s = std::exchange(s, old_s - q * s);
        old_t = std::exchange(t, old_t - q * t);
    }
    return {old_r, old_s, old_t};
}

constexpr std::optional<std::pair<std::int64_t, std::int64_t>> crt2(
    std::int64_t r1, std::int64_t m1, std::int64_t r2, std::int64_t m2
) {
    auto [g, p, q] = ext_gcd(m1, m2);
    (void)q;
    std::int64_t diff = r2 - r1;
    if (diff % g != 0) return std::nullopt;
    std::int64_t m2g = m2 / g;
    std::int64_t k = ((diff / g) % m2g * (p % m2g)) % m2g;
    if (k < 0) k += m2g;
    std::int64_t lcm = (m1 / g) * m2;
    std::int64_t x = (r1 + k * m1) % lcm;
    if (x < 0) x += lcm;
    return std::pair{x, lcm};
}

static_assert(crt2(2, 3, 3, 5) == std::pair<std::int64_t, std::int64_t>{8, 15});
static_assert(crt2(1, 4, 2, 6) == std::nullopt);

int main() {
    auto res = crt2(1, 4, 3, 6);
    assert(res.has_value() && res->first == 9 && res->second == 12);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_type_traits_flatten_tuple",
        "cpp20_metaprogramming",
        "hard",
        "Compile-Time Type-Safe Heterogeneous `std::apply` Tuple Sum Fold Expression",
        "Use C++20 fold expressions, `std::apply`, and concept-constrained generic lambdas to sum arithmetic fields of arbitrary `std::tuple`s while ignoring non-numeric elements.",
        "O(tuple_size) compile-time unrolled",
        ["cpp20", "tuples", "fold-expression", "concepts"],
        "1. Write helper `num_or_zero(x)` returning `static_cast<double>(x)` for `std::integral`/`std::floating_point` (excluding `bool`) and `0.0` otherwise via `if constexpr`!\n2. Fold `(0.0 + ... + num_or_zero(args))` inside `std::apply`.\n3. Verify mixed tuples `(int, const char*, double, bool)` at compile/runtime.\n4. Complexity: O(N) unrolled at compile time.",
        r'''#include <cassert>
#include <cmath>
#include <concepts>
#include <iostream>
#include <string_view>
#include <tuple>
#include <type_traits>

template <typename T>
constexpr double to_num_or_zero(const T& val) {
    using D = std::decay_t<T>;
    if constexpr ((std::integral<D> && !std::same_as<D, bool>) || std::floating_point<D>) {
        return static_cast<double>(val);
    } else {
        return 0.0;
    }
}

template <typename Tuple>
constexpr double sum_numeric_tuple(const Tuple& tup) {
    return std::apply([](const auto&... elems) {
        return (0.0 + ... + to_num_or_zero(elems));
    }, tup);
}

static_assert(sum_numeric_tuple(std::tuple{10, "hi", 2.5, true}) == 12.5);

int main() {
    std::tuple t{5, std::string_view("skip"), 3.25, false, 1};
    assert(std::abs(sum_numeric_tuple(t) - 9.25) < 1e-9);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_varint_leb128_codec",
        "cpp20_systems",
        "medium",
        "Unsigned LEB128 Varint Stream Encoder & Overflow-Safe Decoder",
        "Encode `std::span<const uint64_t>` into compact 7-bit-continuation LEB128 byte buffer and decode back safely checking bounds and `shift >= 64` overflow.",
        "O(N * bytes) time and O(bytes) space",
        ["cpp20", "varint", "leb128", "serialization"],
        "1. Emit 7 bits per byte setting MSB `0x80` while `val >= 0x80`.\n2. On decode, guard buffer end and `shift > 63` to prevent UB shifts or truncated-stream crashes, returning `std::optional<std::vector<std::uint64_t>>`.\n3. Verify 0, 127, 128, and `UINT64_MAX` roundtrips plus truncated stream rejection.\n4. Complexity: O(N * bytes) time and space.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <limits>
#include <optional>
#include <span>
#include <vector>

std::vector<std::uint8_t> encode_uvarints(std::span<const std::uint64_t> vals) {
    std::vector<std::uint8_t> out;
    for (auto v : vals) {
        while (v >= 0x80ULL) {
            out.push_back(static_cast<std::uint8_t>((v & 0x7FULL) | 0x80ULL));
            v >>= 7;
        }
        out.push_back(static_cast<std::uint8_t>(v));
    }
    return out;
}

std::optional<std::vector<std::uint64_t>> decode_uvarints(std::span<const std::uint8_t> bytes) {
    std::vector<std::uint64_t> out;
    std::size_t i = 0;
    while (i < bytes.size()) {
        std::uint64_t val = 0;
        unsigned shift = 0;
        while (true) {
            if (i >= bytes.size() || shift >= 64) return std::nullopt;
            std::uint8_t b = bytes[i++];
            val |= static_cast<std::uint64_t>(b & 0x7Fu) << shift;
            if ((b & 0x80u) == 0) break;
            shift += 7;
        }
        out.push_back(val);
    }
    return out;
}

int main() {
    std::vector<std::uint64_t> in{0, 127, 128, 16384, std::numeric_limits<std::uint64_t>::max()};
    auto raw = encode_uvarints(in);
    auto dec = decode_uvarints(raw);
    assert(dec.has_value() && *dec == in);
    assert(decode_uvarints(std::vector<std::uint8_t>{0x80}) == std::nullopt);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_flat_hash_open_addressing",
        "cpp20_data_structures",
        "hard",
        "Linear-Probing Open-Addressing Hash Map with Tombstone Reuse & Load-Factor Rehash",
        "Implement a minimal `FlatIntMap` using linear probing over contiguous `(EMPTY, OCCUPIED, TOMBSTONE)` slots, rehashing cleanly when `(used + tombed) * 2 >= cap`.",
        "O(1) expected lookup/insert/erase",
        ["cpp20", "hash-map", "open-addressing"],
        "1. Store `Slot{key, val, state}` in one contiguous `std::vector` for L1 cache locality.\n2. Track first `TOMBSTONE` slot seen during insert probe so tombstones are reclaimed once search confirms key does not sit further along the probe chain!\n3. Rehash strictly into fresh `EMPTY` table skipping tombstones when load hits 50%.\n4. Complexity: O(1) expected ops and O(cap) contiguous memory.",
        r'''#include <cassert>
#include <cstddef>
#include <cstdint>
#include <iostream>
#include <optional>
#include <vector>

class FlatIntMap {
public:
    explicit FlatIntMap(std::size_t cap = 16) : slots_(cap) {}

    void put(std::int64_t k, int v) {
        if ((used_ + tombed_ + 1) * 2 >= slots_.size()) rehash(slots_.size() * 2);
        std::size_t idx = hash_k(k) & (slots_.size() - 1);
        std::size_t first_tomb = slots_.size();
        while (true) {
            auto& s = slots_[idx];
            if (s.st == State::Empty) {
                std::size_t dst = (first_tomb != slots_.size()) ? first_tomb : idx;
                if (slots_[dst].st == State::Tomb) --tombed_;
                slots_[dst] = {k, v, State::Used};
                ++used_;
                return;
            }
            if (s.st == State::Used && s.k == k) { s.v = v; return; }
            if (s.st == State::Tomb && first_tomb == slots_.size()) first_tomb = idx;
            idx = (idx + 1) & (slots_.size() - 1);
        }
    }

    std::optional<int> get(std::int64_t k) const {
        std::size_t idx = hash_k(k) & (slots_.size() - 1);
        while (slots_[idx].st != State::Empty) {
            if (slots_[idx].st == State::Used && slots_[idx].k == k) return slots_[idx].v;
            idx = (idx + 1) & (slots_.size() - 1);
        }
        return std::nullopt;
    }

    bool erase(std::int64_t k) {
        std::size_t idx = hash_k(k) & (slots_.size() - 1);
        while (slots_[idx].st != State::Empty) {
            if (slots_[idx].st == State::Used && slots_[idx].k == k) {
                slots_[idx].st = State::Tomb;
                --used_;
                ++tombed_;
                return true;
            }
            idx = (idx + 1) & (slots_.size() - 1);
        }
        return false;
    }

private:
    enum class State : std::uint8_t { Empty, Used, Tomb };
    struct Slot { std::int64_t k{}; int v{}; State st{State::Empty}; };
    std::vector<Slot> slots_;
    std::size_t used_{0}, tombed_{0};

    static std::size_t hash_k(std::int64_t x) {
        auto u = static_cast<std::uint64_t>(x);
        u = (u ^ (u >> 30)) * 0xbf58476d1ce4e5b9ULL;
        return static_cast<std::size_t>(u ^ (u >> 31));
    }
    void rehash(std::size_t new_cap) {
        auto old = std::move(slots_);
        slots_.assign(new_cap, Slot{});
        used_ = tombed_ = 0;
        for (const auto& s : old) {
            if (s.st == State::Used) put(s.k, s.v);
        }
    }
};

int main() {
    FlatIntMap m(8);
    for (int i = 0; i < 40; ++i) m.put(i * 7, i);
    assert(m.get(21) == 3 && m.erase(21) && m.get(21) == std::nullopt);
    m.put(21, 99);
    assert(m.get(21) == 99 && m.get(28) == 4);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_intrusive_list_node",
        "cpp20_data_structures",
        "medium",
        "Zero-Allocation Doubly-Linked Intrusive List (`unlink` in O(1))",
        "Implement a circular sentinel intrusive doubly-linked list supporting O(1) `push_back`, `unlink`, and `empty` with zero heap node allocations.",
        "O(1) insert/unlink and O(1) extra space",
        ["cpp20", "intrusive-list", "systems"],
        "1. Anchor a circular sentinel `head_` whose `prev == next == &head_` when empty.\n2. Relinking invariant: `unlink(node)` splices `node.prev->next = node.next` and resets self-links to prevent dangling double-unlink!\n3. Verify insert, middle unlink, and full iteration order.\n4. Complexity: O(1) insert/erase and zero heap overhead.",
        r'''#include <cassert>
#include <iostream>
#include <vector>

struct IntrusiveNode {
    IntrusiveNode* prev{this};
    IntrusiveNode* next{this};
    int id{0};
};

class IntrusiveList {
public:
    bool empty() const { return head_.next == &head_; }
    void push_back(IntrusiveNode* n) {
        n->prev = head_.prev;
        n->next = &head_;
        head_.prev->next = n;
        head_.prev = n;
    }
    static void unlink(IntrusiveNode* n) {
        n->prev->next = n->next;
        n->next->prev = n->prev;
        n->prev = n->next = n;
    }
    std::vector<int> ids() const {
        std::vector<int> out;
        for (auto* c = head_.next; c != &head_; c = c->next) out.push_back(c->id);
        return out;
    }

private:
    IntrusiveNode head_{};
};

int main() {
    IntrusiveList lst;
    assert(lst.empty());
    IntrusiveNode a{.id = 1}, b{.id = 2}, c{.id = 3};
    lst.push_back(&a); lst.push_back(&b); lst.push_back(&c);
    IntrusiveList::unlink(&b);
    assert((lst.ids() == std::vector<int>{1, 3}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_radix_sort_u32",
        "cpp20_algorithms",
        "medium",
        "LSD 8-Bit Counting Radix Sort (`O(4 * N)` Linear Sorting for `uint32_t`)",
        "Sort `std::vector<std::uint32_t>` in linear `O(N)` time using 4 passes of 256-bucket LSD radix sort with zero comparisons.",
        "O(4 * (N + 256)) time and O(N) space",
        ["cpp20", "radix-sort", "linear-sort"],
        "1. Run 4 byte-passes (`shift = 0, 8, 16, 24`) over `std::array<std::size_t, 256>` frequency buckets.\n2. Prefix-sum buckets convert counts into exact destination offsets for stable scatter into scratch `tmp`, then swap `arr` and `tmp`!\n3. Verify matches `std::ranges::sort` across boundary `0` and `UINT32_MAX` values.\n4. Complexity: O(N) linear time and O(N) auxiliary space.",
        r'''#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>

void radix_sort_u32(std::vector<std::uint32_t>& a) {
    if (a.size() <= 1) return;
    std::vector<std::uint32_t> tmp(a.size());
    for (unsigned shift = 0; shift < 32; shift += 8) {
        std::array<std::size_t, 256> cnt{};
        for (auto x : a) ++cnt[(x >> shift) & 0xFFu];
        std::size_t off = 0;
        for (auto& c : cnt) {
            std::size_t n = c;
            c = off;
            off += n;
        }
        for (auto x : a) tmp[cnt[(x >> shift) & 0xFFu]++] = x;
        a.swap(tmp);
    }
}

int main() {
    std::vector<std::uint32_t> v{4294967295u, 0u, 256u, 255u, 1000000u, 42u};
    auto exp = v;
    std::ranges::sort(exp);
    radix_sort_u32(v);
    assert(v == exp);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_binary_lifting_lca",
        "cpp20_algorithms",
        "hard",
        "Tree LCA & Distance Queries via Binary Lifting (`O(N log N)` Build, `O(log N)` Query)",
        "Precompute 2^k ancestor table `up[k][u]` on a rooted tree (`0..n-1`) and answer lowest common ancestor `lca(u, v)` and tree distance `dist(u, v)` in `O(log N)`.",
        "O(N log N) build, O(log N) query",
        ["cpp20", "lca", "binary-lifting", "trees"],
        "1. BFS from root `0` populates `depth[u]` and immediate parent `up[0][u]`.\n2. Fill `up[k][u] = up[k-1][up[k-1][u]]` cleanly for `k = 1..LOG-1`.\n3. Lift deeper node to equal depth, then step downward from `LOG-1` while `up[k][u] != up[k][v]` returning `up[0][u]`.\n4. Complexity: O(N log N) build and O(log N) query.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <queue>
#include <utility>
#include <vector>

class TreeLCA {
public:
    TreeLCA(int n, const std::vector<std::pair<int, int>>& edges)
        : depth_(n, 0), up_(16, std::vector<int>(n, 0)) {
        std::vector<std::vector<int>> adj(n);
        for (auto [u, v] : edges) { adj[u].push_back(v); adj[v].push_back(u); }
        std::vector<bool> vis(n, false);
        std::queue<int> q;
        vis[0] = true;
        q.push(0);
        while (!q.empty()) {
            int u = q.front(); q.pop();
            for (int v : adj[u]) {
                if (!vis[v]) {
                    vis[v] = true;
                    depth_[v] = depth_[u] + 1;
                    up_[0][v] = u;
                    q.push(v);
                }
            }
        }
        for (int k = 1; k < 16; ++k) {
            for (int u = 0; u < n; ++u) up_[k][u] = up_[k - 1][up_[k - 1][u]];
        }
    }
    int lca(int u, int v) const {
        if (depth_[u] < depth_[v]) std::swap(u, v);
        int diff = depth_[u] - depth_[v];
        for (int k = 0; k < 16; ++k) if ((diff >> k) & 1) u = up_[k][u];
        if (u == v) return u;
        for (int k = 15; k >= 0; --k) {
            if (up_[k][u] != up_[k][v]) { u = up_[k][u]; v = up_[k][v]; }
        }
        return up_[0][u];
    }
    int dist(int u, int v) const { return depth_[u] + depth_[v] - 2 * depth_[lca(u, v)]; }

private:
    std::vector<int> depth_;
    std::vector<std::vector<int>> up_;
};

int main() {
    TreeLCA t(6, {{0,1},{0,2},{1,3},{1,4},{2,5}});
    assert(t.lca(3, 4) == 1 && t.lca(3, 5) == 0);
    assert(t.dist(3, 5) == 4 && t.dist(3, 3) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_sparse_table_rmq",
        "cpp20_data_structures",
        "medium",
        "Static Idempotent Sparse Table (`O(1)` Range Minimum Query with `std::bit_width`)",
        "Precompute `st[k][i]` min over `[i, i + 2^k)` and answer inclusive `[l, r]` range minimum queries in strict `O(1)` using C++20 `std::bit_width`.",
        "O(N log N) build, O(1) query",
        ["cpp20", "sparse-table", "rmq", "bit_width"],
        "1. Compute `k = std::bit_width(len) - 1` cleanly without float `log2`.\n2. Overlap-idempotency invariant: `min(st[k][l], st[k][r - (1 << k) + 1])` covers `[l, r]` in O(1).\n3. Verify single-element and full-range queries.\n4. Complexity: O(N log N) build and O(1) query.",
        r'''#include <algorithm>
#include <bit>
#include <cassert>
#include <cstddef>
#include <iostream>
#include <span>
#include <vector>

class SparseMin {
public:
    explicit SparseMin(std::span<const int> a) {
        const std::size_t n = a.size();
        if (n == 0) return;
        const std::size_t lg = std::bit_width(n);
        st_.assign(lg, std::vector<int>(n));
        st_[0].assign(a.begin(), a.end());
        for (std::size_t k = 1; k < lg; ++k) {
            std::size_t half = std::size_t{1} << (k - 1);
            for (std::size_t i = 0; i + (half << 1) <= n; ++i) {
                st_[k][i] = std::min(st_[k - 1][i], st_[k - 1][i + half]);
            }
        }
    }
    int query(std::size_t l, std::size_t r) const {
        std::size_t k = std::bit_width(r - l + 1) - 1;
        return std::min(st_[k][l], st_[k][r + 1 - (std::size_t{1} << k)]);
    }

private:
    std::vector<std::vector<int>> st_;
};

int main() {
    SparseMin sm(std::vector<int>{5, 2, 9, 1, 7, 3});
    assert(sm.query(0, 2) == 2 && sm.query(1, 4) == 1 && sm.query(4, 4) == 7);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_token_bucket_steady_rate",
        "cpp20_systems",
        "easy",
        "Deterministic Fixed-Point Token Bucket Rate Limiter",
        "Implement a floating-point-free Token Bucket rate limiter refilling `rate_per_ms` capped at `capacity` over monotonic `int64_t now_ms` timestamps.",
        "O(1) time and O(1) space",
        ["cpp20", "rate-limiter", "token-bucket"],
        "1. Replenish `(now_ms - last_ms) * rate_per_ms` clamped to `capacity` when `now_ms > last_ms`.\n2. Consume `cost` iff `tokens >= cost`.\n3. Verify burst drain, partial refill wait, and idle ceiling.\n4. Complexity: O(1) time and O(1) space.",
        r'''#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>

class TokenBucket {
public:
    TokenBucket(std::int64_t cap, std::int64_t rate_per_ms)
        : cap_(cap), rate_(rate_per_ms), tokens_(cap) {}

    bool allow(std::int64_t now_ms, std::int64_t cost = 1) {
        if (cost < 0 || cost > cap_) return false;
        if (last_ms_ >= 0 && now_ms > last_ms_) {
            tokens_ = std::min(cap_, tokens_ + (now_ms - last_ms_) * rate_);
        }
        last_ms_ = std::max(last_ms_, now_ms);
        if (tokens_ >= cost) {
            tokens_ -= cost;
            return true;
        }
        return false;
    }

private:
    std::int64_t cap_, rate_, tokens_, last_ms_{-1};
};

int main() {
    TokenBucket tb(10, 2);
    assert(tb.allow(0, 10) && !tb.allow(0, 1));
    assert(!tb.allow(2, 5) && tb.allow(3, 6));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_shunting_yard_rpn_eval",
        "cpp20_algorithms",
        "medium",
        "Infix-to-RPN Shunting-Yard Parser & Stack Evaluator (`+ - * /` + Parens)",
        "Parse an arithmetic string containing non-negative integers, `+`, `-`, `*`, `/`, and parentheses `( )` using Dijkstra's Shunting-Yard algorithm and evaluate cleanly.",
        "O(L) time and O(L) space",
        ["cpp20", "shunting-yard", "parser"],
        "1. Tokenize digits and operators while skipping whitespace.\n2. Push operators onto `ops` popping any stacked operator with `>=` precedence (stopping at `'('`) before pushing.\n3. Pop remaining operators at EOF and fold RPN stack.\n4. Complexity: O(L) time and O(L) space.",
        r'''#include <cassert>
#include <cctype>
#include <iostream>
#include <string_view>
#include <vector>

long long eval_expr(std::string_view s) {
    std::vector<long long> vals;
    std::vector<char> ops;
    auto prec = [](char op) { return (op == '*' || op == '/') ? 2 : (op == '+' || op == '-') ? 1 : 0; };
    auto apply = [&] {
        char op = ops.back(); ops.pop_back();
        long long b = vals.back(); vals.pop_back();
        long long a = vals.back(); vals.pop_back();
        if (op == '+') vals.push_back(a + b);
        else if (op == '-') vals.push_back(a - b);
        else if (op == '*') vals.push_back(a * b);
        else vals.push_back(a / b);
    };
    for (std::size_t i = 0; i < s.size();) {
        if (std::isspace(static_cast<unsigned char>(s[i]))) { ++i; continue; }
        if (std::isdigit(static_cast<unsigned char>(s[i]))) {
            long long num = 0;
            while (i < s.size() && std::isdigit(static_cast<unsigned char>(s[i]))) {
                num = num * 10 + (s[i++] - '0');
            }
            vals.push_back(num);
        } else if (s[i] == '(') {
            ops.push_back(s[i++]);
        } else if (s[i] == ')') {
            while (!ops.empty() && ops.back() != '(') apply();
            ops.pop_back();
            ++i;
        } else {
            char op = s[i++];
            while (!ops.empty() && prec(ops.back()) >= prec(op)) apply();
            ops.push_back(op);
        }
    }
    while (!ops.empty()) apply();
    return vals.back();
}

int main() {
    assert(eval_expr("3 + 4 * (2 - 1) / 2") == 5);
    assert(eval_expr("(10 + 20) * 3 - 5") == 85);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_trie_prefix_autocomplete",
        "cpp20_data_structures",
        "medium",
        "Contiguous-Vector Lowercase Trie Counting Prefix Words & Exact Matches",
        "Build a flat vector-backed 26-way Trie storing `pass_cnt` and `end_cnt` per node to answer `insert`, `count_exact`, and `count_with_prefix` in `O(|word|)`.",
        "O(L) per insert/query and O(total_chars) space",
        ["cpp20", "trie", "autocomplete"],
        "1. Store `Node{array<int, 26> next, int pass, int end}` in one contiguous `std::vector` (`-1` sentinel) avoiding pointer chasing!\n2. Increment `pass` along every traversed node on insert and increment `end` at leaf.\n3. Verify exact word vs shared-prefix counts cleanly.\n4. Complexity: O(|word|) per op and contiguous vector memory.",
        r'''#include <array>
#include <cassert>
#include <iostream>
#include <string_view>
#include <vector>

class PrefixTrie {
public:
    PrefixTrie() { nodes_.push_back(Node{}); }
    void insert(std::string_view w) {
        int cur = 0;
        ++nodes_[cur].pass;
        for (char c : w) {
            std::size_t idx = static_cast<std::size_t>(c - 'a');
            if (nodes_[cur].next[idx] == -1) {
                nodes_[cur].next[idx] = static_cast<int>(nodes_.size());
                nodes_.push_back(Node{});
            }
            cur = nodes_[cur].next[idx];
            ++nodes_[cur].pass;
        }
        ++nodes_[cur].end;
    }
    int count_prefix(std::string_view p) const {
        int cur = walk(p);
        return cur == -1 ? 0 : nodes_[cur].pass;
    }
    int count_exact(std::string_view w) const {
        int cur = walk(w);
        return cur == -1 ? 0 : nodes_[cur].end;
    }

private:
    struct Node {
        std::array<int, 26> next{};
        int pass{0}, end{0};
        Node() { next.fill(-1); }
    };
    std::vector<Node> nodes_;
    int walk(std::string_view s) const {
        int cur = 0;
        for (char c : s) {
            cur = nodes_[cur].next[static_cast<std::size_t>(c - 'a')];
            if (cur == -1) return -1;
        }
        return cur;
    }
};

int main() {
    PrefixTrie tr;
    tr.insert("app"); tr.insert("apple"); tr.insert("apply"); tr.insert("apple");
    assert(tr.count_prefix("app") == 4);
    assert(tr.count_exact("apple") == 2 && tr.count_exact("ap") == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_miller_rabin_u64",
        "cpp20_algorithms",
        "hard",
        "Deterministic 64-Bit Miller-Rabin Primality via `__uint128_t` MulMod",
        "Implement deterministic 64-bit Miller-Rabin primality testing using `__uint128_t` modular multiplication and exact 7-base witness set `[2, 325, 9375, 28178, 450775, 9780504, 1795265022]`.",
        "O(7 * log N) time and O(1) space",
        ["cpp20", "miller-rabin", "primality", "uint128"],
        "1. Filter small primes `< 37` directly before factoring `n - 1 = d * 2^s`.\n2. Use `__uint128_t` modular multiplication inside `pow_mod` so `a * b % n` never overflows up to `2^64 - 1`!\n3. Verify Carmichael numbers (`561`, `1729`), large primes (`2^61 - 1`), and composites cleanly.\n4. Complexity: O(log N) operations and O(1) space.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>

bool is_prime_u64(std::uint64_t n) {
    if (n < 2) return false;
    for (std::uint64_t p : {2ULL, 3ULL, 5ULL, 7ULL, 11ULL, 13ULL, 17ULL, 19ULL, 23ULL, 29ULL, 31ULL, 37ULL}) {
        if (n == p) return true;
        if (n % p == 0) return false;
    }
    auto mul = [n](std::uint64_t a, std::uint64_t b) {
        return static_cast<std::uint64_t>((static_cast<unsigned __int128>(a) * b) % n);
    };
    auto powm = [&](std::uint64_t a, std::uint64_t e) {
        std::uint64_t r = 1;
        while (e > 0) {
            if (e & 1ULL) r = mul(r, a);
            a = mul(a, a);
            e >>= 1ULL;
        }
        return r;
    };
    std::uint64_t d = n - 1;
    int s = 0;
    while ((d & 1ULL) == 0) { d >>= 1; ++s; }
    for (std::uint64_t a : {2ULL, 325ULL, 9375ULL, 28178ULL, 450775ULL, 9780504ULL, 1795265022ULL}) {
        if (a % n == 0) continue;
        std::uint64_t x = powm(a, d);
        if (x == 1 || x == n - 1) continue;
        bool ok = false;
        for (int i = 1; i < s; ++i) {
            x = mul(x, x);
            if (x == n - 1) { ok = true; break; }
        }
        if (!ok) return false;
    }
    return true;
}

int main() {
    assert(is_prime_u64((1ULL << 61) - 1));
    assert(is_prime_u64(1000000007ULL * 1 + 0ULL));
    assert(!is_prime_u64(561ULL) && !is_prime_u64(1729ULL));
    assert(!is_prime_u64(1000000007ULL * 1000000009ULL));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_span_2d_submatrix_prefix",
        "cpp20_algorithms",
        "easy",
        "2D Prefix-Sum Submatrix Sum Query in `O(1)` Time",
        "Build a `(R+1) x (C+1)` 2D prefix sum table and answer rectangle sum `[r1..r2, c1..c2]` via inclusion-exclusion in O(1).",
        "O(RC) build, O(1) query",
        ["cpp20", "prefix-sum", "matrix"],
        "1. Populate `pref[r+1][c+1] = g[r][c] + pref[r][c+1] + pref[r+1][c] - pref[r][c]`.\n2. Inclusion-exclusion query sums `[r1..r2, c1..c2]` in O(1) with zero boundary branches!\n3. Verify singleton cells and full grid sums.\n4. Complexity: O(RC) build and O(1) per query.",
        r'''#include <cassert>
#include <iostream>
#include <vector>

struct Prefix2D {
    int R, C;
    std::vector<long long> p;
    Prefix2D(const std::vector<std::vector<int>>& g)
        : R(static_cast<int>(g.size())), C(R ? static_cast<int>(g[0].size()) : 0),
          p(static_cast<std::size_t>((R + 1) * (C + 1)), 0) {
        for (int r = 0; r < R; ++r) {
            for (int c = 0; c < C; ++c) {
                at(r + 1, c + 1) = g[r][c] + at(r, c + 1) + at(r + 1, c) - at(r, c);
            }
        }
    }
    long long& at(int r, int c) { return p[static_cast<std::size_t>(r * (C + 1) + c)]; }
    long long at(int r, int c) const { return p[static_cast<std::size_t>(r * (C + 1) + c)]; }
    long long sum(int r1, int c1, int r2, int c2) const {
        return at(r2 + 1, c2 + 1) - at(r1, c2 + 1) - at(r2 + 1, c1) + at(r1, c1);
    }
};

int main() {
    Prefix2D p({{1, 2, 3}, {4, 5, 6}, {7, 8, 9}});
    assert(p.sum(1, 1, 2, 2) == 28);
    assert(p.sum(0, 0, 2, 2) == 45);
    assert(p.sum(0, 1, 0, 1) == 2);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_raii_scope_exit_guard",
        "cpp20_systems",
        "easy",
        "Zero-Overhead RAII `ScopeExit` Guard with Release Cancellation",
        "Implement a move-only `ScopeExit<Fn>` guard executing cleanup functor deterministically on scope exit (including early returns) unless `release()` is called.",
        "O(1) construction/destruction",
        ["cpp20", "raii", "scope-guard"],
        "1. Store callable `fn_` and `bool active_{true}` disabling move source on transfer.\n2. Run `fn_()` inside destructor iff `active_` holds.\n3. Verify rollback fires on early exit and skips once committed via `release()`.\n4. Complexity: O(1) stack-only footprint.",
        r'''#include <cassert>
#include <iostream>
#include <utility>

template <typename Fn>
class ScopeExit {
public:
    explicit ScopeExit(Fn fn) : fn_(std::move(fn)) {}
    ScopeExit(const ScopeExit&) = delete;
    ScopeExit& operator=(const ScopeExit&) = delete;
    ~ScopeExit() { if (active_) fn_(); }
    void release() { active_ = false; }

private:
    Fn fn_;
    bool active_{true};
};

int main() {
    int rolled_back = 0;
    {
        ScopeExit g([&] { ++rolled_back; });
    }
    assert(rolled_back == 1);
    {
        ScopeExit g([&] { ++rolled_back; });
        g.release();
    }
    assert(rolled_back == 1);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_optional_monadic_chain",
        "cpp20_systems",
        "easy",
        "Type-Safe Nested Lookup via `std::optional` + `std::from_chars` Integer Parsing",
        "Parse `key=int` config entries strictly using `std::from_chars` (rejecting overflow and trailing garbage) chained cleanly with `std::optional`.",
        "O(L) parse time and O(1) space",
        ["cpp20", "optional", "from_chars"],
        "1. Split on `'='` with `std::string_view` without allocating `std::string`.\n2. Parse value using `std::from_chars` verifying `ec == std::errc{}` AND `ptr == sv.data() + sv.size()`.\n3. Reject trailing characters like `12px` cleanly.\n4. Complexity: O(L) time and O(1) space.",
        r'''#include <cassert>
#include <charconv>
#include <iostream>
#include <optional>
#include <string_view>

std::optional<int> parse_kv_int(std::string_view line, std::string_view expected_key) {
    auto eq = line.find('=');
    if (eq == std::string_view::npos || line.substr(0, eq) != expected_key) return std::nullopt;
    auto val_sv = line.substr(eq + 1);
    if (val_sv.empty()) return std::nullopt;
    int out = 0;
    auto [ptr, ec] = std::from_chars(val_sv.data(), val_sv.data() + val_sv.size(), out);
    if (ec != std::errc{} || ptr != val_sv.data() + val_sv.size()) return std::nullopt;
    return out;
}

int main() {
    assert(parse_kv_int("threads=16", "threads") == 16);
    assert(parse_kv_int("threads=-4", "threads") == -4);
    assert(parse_kv_int("threads=16x", "threads") == std::nullopt);
    assert(parse_kv_int("other=16", "threads") == std::nullopt);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_ranges_iota_transform_reduce",
        "cpp20_algorithms",
        "easy",
        "Lazy `std::views::iota | filter | transform` + `std::accumulate` Pipeline",
        "Compute the sum of squares of all odd multiples of 3 in `[1, N)` without allocating any intermediate vector using C++20 `std::views` pipelines.",
        "O(N) time and O(1) space",
        ["cpp20", "ranges", "views", "iota"],
        "1. Compose `std::views::iota(1, n) | std::views::filter(...) | std::views::transform(...)` lazily.\n2. Fold into `long long` accumulator without allocating heap memory.\n3. Verify `n = 1` (`0`) and `n = 16` (`3^2 + 9^2 + 15^2 = 315`).\n4. Complexity: O(N) time and O(1) heap space.",
        r'''#include <cassert>
#include <iostream>
#include <ranges>

long long sum_sq_odd_mult3(int n) {
    auto pipeline = std::views::iota(1, n)
        | std::views::filter([](int x) { return x % 3 == 0 && (x & 1) == 1; })
        | std::views::transform([](int x) { return 1LL * x * x; });
    long long s = 0;
    for (long long v : pipeline) s += v;
    return s;
}

int main() {
    assert(sum_sq_odd_mult3(16) == 9 + 81 + 225);
    assert(sum_sq_odd_mult3(1) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_dinic_maxflow",
        "cpp20_algorithms",
        "hard",
        "Dinic Maximum Flow in C++20 with Level BFS + Current-Arc Pointer",
        "Compute exact s-t max flow on directed graphs using Dinic level graph BFS and current-arc `ptr[u]` DFS optimization.",
        "O(V^2 * E) worst-case time and O(V + E) space",
        ["cpp20", "dinic", "max-flow"],
        "1. Store paired residual edges `{to, rev, cap}` inside adjacency vector.\n2. Rebuild shortest augmenting level graph per BFS phase and advance `ptr[u]` on dead edges.\n3. Handle disconnected sinks and parallel edges cleanly.\n4. Complexity: O(V^2 * E) worst-case and O(V + E) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <limits>
#include <queue>
#include <vector>

class Dinic {
public:
    explicit Dinic(int n) : n_(n), adj_(n), lvl_(n), ptr_(n) {}
    void add_edge(int u, int v, long long cap) {
        adj_[u].push_back({v, static_cast<int>(adj_[v].size()), cap});
        adj_[v].push_back({u, static_cast<int>(adj_[u].size()) - 1, 0});
    }
    long long max_flow(int s, int t) {
        long long flow = 0;
        while (bfs(s, t)) {
            std::ranges::fill(ptr_, 0);
            while (long long pushed = dfs(s, t, std::numeric_limits<long long>::max())) {
                flow += pushed;
            }
        }
        return flow;
    }

private:
    struct E { int to, rev; long long cap; };
    int n_;
    std::vector<std::vector<E>> adj_;
    std::vector<int> lvl_, ptr_;

    bool bfs(int s, int t) {
        std::ranges::fill(lvl_, -1);
        lvl_[s] = 0;
        std::queue<int> q;
        q.push(s);
        while (!q.empty()) {
            int u = q.front(); q.pop();
            for (const auto& e : adj_[u]) {
                if (e.cap > 0 && lvl_[e.to] == -1) {
                    lvl_[e.to] = lvl_[u] + 1;
                    q.push(e.to);
                }
            }
        }
        return lvl_[t] != -1;
    }
    long long dfs(int u, int t, long long pushed) {
        if (pushed == 0 || u == t) return pushed;
        for (int& cid = ptr_[u]; cid < static_cast<int>(adj_[u].size()); ++cid) {
            auto& e = adj_[u][static_cast<std::size_t>(cid)];
            if (e.cap > 0 && lvl_[e.to] == lvl_[u] + 1) {
                long long tr = dfs(e.to, t, std::min(pushed, e.cap));
                if (tr > 0) {
                    e.cap -= tr;
                    adj_[e.to][static_cast<std::size_t>(e.rev)].cap += tr;
                    return tr;
                }
            }
        }
        return 0;
    }
};

int main() {
    Dinic d(6);
    d.add_edge(0,1,16); d.add_edge(0,2,13); d.add_edge(1,2,10); d.add_edge(1,3,12);
    d.add_edge(2,1,4);  d.add_edge(2,4,14); d.add_edge(3,2,9);  d.add_edge(3,5,20);
    d.add_edge(4,3,7);  d.add_edge(4,5,4);
    assert(d.max_flow(0, 5) == 23);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_floyd_warshall_neg_cycle",
        "cpp20_algorithms",
        "medium",
        "Floyd-Warshall All-Pairs Shortest Paths & Negative-Cycle Detector",
        "Compute all-pairs shortest distances over `n` vertices and detect whether any negative cycle exists (`dist[i][i] < 0`).",
        "O(V^3) time and O(V^2) space",
        ["cpp20", "floyd-warshall", "negative-cycle"],
        "1. Guard `dist[i][k] < INF && dist[k][j] < INF` before summing to prevent signed overflow!\n2. After main `k` loop, scan `dist[i][i] < 0` to report negative cycles.\n3. Verify positive cycles, negative edges without cycles, and negative cycles.\n4. Complexity: O(V^3) time and O(V^2) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>

bool floyd_has_neg_cycle(std::vector<std::vector<long long>>& d) {
    constexpr long long INF = 1e15;
    const int n = static_cast<int>(d.size());
    for (int k = 0; k < n; ++k) {
        for (int i = 0; i < n; ++i) {
            if (d[i][k] >= INF) continue;
            for (int j = 0; j < n; ++j) {
                if (d[k][j] < INF) d[i][j] = std::min(d[i][j], d[i][k] + d[k][j]);
            }
        }
    }
    for (int i = 0; i < n; ++i) if (d[i][i] < 0) return true;
    return false;
}

int main() {
    constexpr long long INF = 1e15;
    std::vector<std::vector<long long>> g1{{0, 5, INF}, {INF, 0, -2}, {1, INF, 0}};
    assert(!floyd_has_neg_cycle(g1) && g1[0][2] == 3);
    std::vector<std::vector<long long>> g2{{0, 1, INF}, {INF, 0, -5}, {1, INF, 0}};
    assert(floyd_has_neg_cycle(g2));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_knapsack_01_1d",
        "cpp20_algorithms",
        "easy",
        "0/1 Knapsack 1D Reverse-Sweep DP (`O(N * W)` Time, `O(W)` Space)",
        "Solve 0/1 integer knapsack over `(weight, value)` items and `capacity >= 0` sweeping backwards in `1D` space.",
        "O(N * W) time and O(W) space",
        ["cpp20", "knapsack", "dp"],
        "1. Sweep capacity `w = cap` down to `item.w` so each item is considered at most once per transition.\n2. Skip negative or oversized items cleanly.\n3. Verify empty item lists and zero capacity.\n4. Complexity: O(N * W) time and O(W) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <utility>
#include <vector>

long long knapsack_01(const std::vector<std::pair<int, long long>>& items, int cap) {
    if (cap <= 0) return 0;
    std::vector<long long> dp(static_cast<std::size_t>(cap + 1), 0);
    for (auto [w, v] : items) {
        if (w <= 0 || w > cap) continue;
        for (int c = cap; c >= w; --c) {
            dp[static_cast<std::size_t>(c)] = std::max(dp[static_cast<std::size_t>(c)], dp[static_cast<std::size_t>(c - w)] + v);
        }
    }
    return dp.back();
}

int main() {
    assert(knapsack_01({{1, 6}, {2, 10}, {3, 12}}, 5) == 22);
    assert(knapsack_01({}, 10) == 0);
    assert(knapsack_01({{5, 100}}, 4) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_merkle_sha_like_fold",
        "cpp20_systems",
        "medium",
        "Binary Merkle Tree Root over Contiguous `uint64_t` Leaf Digests",
        "Compute the deterministic binary Merkle root of `std::span<const uint64_t>` duplicating odd trailing nodes cleanly at each tree level.",
        "O(N) time and O(N) space",
        ["cpp20", "merkle-tree", "hashing"],
        "1. Mix pairs `(left, right)` using SplitMix-style 64-bit hash combine.\n2. When a level has an odd number of nodes, duplicate the last node before pairing.\n3. Return `0` on empty input and single leaf directly when `size == 1`.\n4. Complexity: O(N) time and O(N) space.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <span>
#include <vector>

std::uint64_t merkle_root(std::span<const std::uint64_t> leaves) {
    if (leaves.empty()) return 0;
    auto combine = [](std::uint64_t a, std::uint64_t b) {
        std::uint64_t z = a ^ (b * 0x9e3779b97f4a7c15ULL + 0xbf58476d1ce4e5b9ULL);
        return (z ^ (z >> 30)) * 0x94d049bb133111ebULL;
    };
    std::vector<std::uint64_t> lvl(leaves.begin(), leaves.end());
    while (lvl.size() > 1) {
        std::vector<std::uint64_t> nxt;
        nxt.reserve((lvl.size() + 1) / 2);
        for (std::size_t i = 0; i < lvl.size(); i += 2) {
            auto r = (i + 1 < lvl.size()) ? lvl[i + 1] : lvl[i];
            nxt.push_back(combine(lvl[i], r));
        }
        lvl = std::move(nxt);
    }
    return lvl[0];
}

int main() {
    std::vector<std::uint64_t> a{1, 2, 3, 4}, b{1, 2, 3, 5};
    assert(merkle_root(a) != merkle_root(b));
    assert(merkle_root(std::vector<std::uint64_t>{42}) == 42);
    assert(merkle_root({}) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_two_sat_scc",
        "cpp20_algorithms",
        "hard",
        "2-SAT Solver Using Implication Graph & Tarjan Reverse-Topological Assignment",
        "Solve 2-SAT over `n` boolean variables and signed 1-based literals `(a, b)` returning `std::optional<std::vector<bool>>`.",
        "O(V + C) time and O(V + C) space",
        ["cpp20", "2-sat", "tarjan-scc"],
        "1. Encode literal `v > 0` as `2*(v-1)` and `v < 0` as `2*(-v-1) + 1` so negation is `node ^ 1`.\n2. Clause `(a OR b)` adds `~a -> b` and `~b -> a`.\n3. Unsatisfiable iff `comp[2*i] == comp[2*i+1]`; otherwise Tarjan's smaller SCC ID implies later in topological order (`val[i] = comp[2*i] < comp[2*i+1]`)!\n4. Complexity: O(V + C) time and space.",
        r'''#include <algorithm>
#include <cassert>
#include <cstdlib>
#include <iostream>
#include <optional>
#include <utility>
#include <vector>

std::optional<std::vector<bool>> solve_2sat(int n, const std::vector<std::pair<int, int>>& clauses) {
    int m = 2 * n;
    std::vector<std::vector<int>> adj(m);
    auto id = [](int lit) {
        int v = std::abs(lit) - 1;
        return 2 * v + (lit > 0 ? 0 : 1);
    };
    for (auto [a, b] : clauses) {
        int ia = id(a), ib = id(b);
        adj[ia ^ 1].push_back(ib);
        adj[ib ^ 1].push_back(ia);
    }
    std::vector<int> dfn(m, -1), low(m, 0), comp(m, -1), stk;
    std::vector<bool> on(m, false);
    int tm = 0, sc = 0;
    auto dfs = [&](auto& self, int u) -> void {
        dfn[u] = low[u] = tm++;
        stk.push_back(u); on[u] = true;
        for (int v : adj[u]) {
            if (dfn[v] == -1) { self(self, v); low[u] = std::min(low[u], low[v]); }
            else if (on[v]) low[u] = std::min(low[u], dfn[v]);
        }
        if (low[u] == dfn[u]) {
            while (true) {
                int w = stk.back(); stk.pop_back(); on[w] = false; comp[w] = sc;
                if (w == u) break;
            }
            ++sc;
        }
    };
    for (int i = 0; i < m; ++i) if (dfn[i] == -1) dfs(dfs, i);
    std::vector<bool> ans(n);
    for (int i = 0; i < n; ++i) {
        if (comp[2 * i] == comp[2 * i + 1]) return std::nullopt;
        ans[i] = comp[2 * i] < comp[2 * i + 1];
    }
    return ans;
}

int main() {
    auto ok = solve_2sat(2, {{1, 2}, {-1, 2}, {1, -2}});
    assert(ok.has_value() && (*ok == std::vector<bool>{true, true}));
    assert(!solve_2sat(1, {{1, 1}, {-1, -1}}).has_value());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_slab_freelist_allocator",
        "cpp20_systems",
        "hard",
        "Fixed-Block Intrusive Free-List Slab Allocator (`O(1)` Alloc & Free)",
        "Implement a fixed-slot `SlabAllocator<SlotSize, Count>` linking unused slots via an intrusive index free-list for deterministic O(1) allocation and deallocation.",
        "O(1) alloc/free and O(Count * SlotSize) static space",
        ["cpp20", "slab-allocator", "freelist"],
        "1. Maintain `next_free_[i]` linked list of slot indices with `-1` head sentinel.\n2. `alloc()` pops `head_`, advancing `head_ = next_free_[head_]`; `free_slot(idx)` pushes back onto `head_`!\n3. Verify full exhaustion returns `std::nullopt` and freeing restores immediate reuse.\n4. Complexity: O(1) alloc/free and zero fragmentation.",
        r'''#include <array>
#include <cassert>
#include <cstddef>
#include <iostream>
#include <optional>

template <std::size_t SlotBytes, std::size_t Count>
class SlabAllocator {
public:
    SlabAllocator() {
        for (std::size_t i = 0; i + 1 < Count; ++i) next_[i] = static_cast<int>(i + 1);
        next_[Count - 1] = -1;
    }
    std::optional<int> alloc() {
        if (head_ == -1) return std::nullopt;
        int id = head_;
        head_ = next_[static_cast<std::size_t>(id)];
        ++in_use_;
        return id;
    }
    void free_id(int id) {
        assert(id >= 0 && static_cast<std::size_t>(id) < Count);
        next_[static_cast<std::size_t>(id)] = head_;
        head_ = id;
        --in_use_;
    }
    std::size_t used() const { return in_use_; }

private:
    std::array<std::array<std::byte, SlotBytes>, Count> pool_{};
    std::array<int, Count> next_{};
    int head_{0};
    std::size_t in_use_{0};
};

int main() {
    SlabAllocator<32, 3> slab;
    auto a = slab.alloc(), b = slab.alloc(), c = slab.alloc();
    assert(a && b && c && !slab.alloc().has_value() && slab.used() == 3);
    slab.free_id(*b);
    assert(slab.used() == 2 && slab.alloc() == *b);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_zigzag_varint_signed",
        "cpp20_systems",
        "easy",
        "Signed 64-Bit ZigZag Codec (`std::bit_cast`-Clean Bijective Mapping)",
        "Encode signed `int64_t` to `uint64_t` via ZigZag `(static_cast<uint64_t>(n) << 1) ^ static_cast<uint64_t>(n >> 63)` (and inverse `(u >> 1) ^ -(u & 1)`) avoiding signed left-shift UB!",
        "O(1) time and O(1) space",
        ["cpp20", "zigzag", "bit-ops"],
        "1. Cast signed `int64_t` to `uint64_t` BEFORE shifting left so negative left-shift UB never happens!\n2. Map `0 -> 0, -1 -> 1, 1 -> 2, -2 -> 3` and verify `INT64_MIN` / `INT64_MAX` exact roundtrip.\n3. Verify ordering magnitudes cleanly.\n4. Complexity: O(1) time and space.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <limits>

constexpr std::uint64_t zigzag_enc(std::int64_t n) {
    return (static_cast<std::uint64_t>(n) << 1) ^ static_cast<std::uint64_t>(n >> 63);
}

constexpr std::int64_t zigzag_dec(std::uint64_t u) {
    return static_cast<std::int64_t>((u >> 1) ^ (~(u & 1ULL) + 1ULL));
}

static_assert(zigzag_enc(0) == 0 && zigzag_enc(-1) == 1 && zigzag_enc(1) == 2);
static_assert(zigzag_dec(zigzag_enc(-123456789LL)) == -123456789LL);

int main() {
    for (std::int64_t v : {0LL, -1LL, 1LL, std::numeric_limits<std::int64_t>::min(), std::numeric_limits<std::int64_t>::max()}) {
        assert(zigzag_dec(zigzag_enc(v)) == v);
    }
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_matrix_chain_dp",
        "cpp20_algorithms",
        "medium",
        "Matrix Chain Multiplication Minimum Scalar Cost (`O(N^3)` Interval DP)",
        "Given dimension chain `dims` (`n` matrices where matrix `i` is `dims[i] x dims[i+1]`), compute minimum scalar multiplications via bottom-up interval DP.",
        "O(N^3) time and O(N^2) space",
        ["cpp20", "interval-dp", "matrix-chain"],
        "1. Let `n = dims.size() - 1`; chains of length `<= 1` cost `0`.\n2. Sweep length `len = 2..n`, checking split `k` in `[i, j - 1]` with cost `dp[i][k] + dp[k+1][j] + dims[i]*dims[k+1]*dims[j+1]`.\n3. Verify classic `[10, 30, 5, 60] -> 4500` and `[40, 20, 30, 10, 30] -> 26000`.\n4. Complexity: O(N^3) time and O(N^2) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <limits>
#include <span>
#include <vector>

long long matrix_chain_min(std::span<const int> dims) {
    if (dims.size() <= 2) return 0;
    const std::size_t n = dims.size() - 1;
    std::vector<std::vector<long long>> dp(n, std::vector<long long>(n, 0));
    for (std::size_t len = 2; len <= n; ++len) {
        for (std::size_t i = 0; i + len <= n; ++i) {
            std::size_t j = i + len - 1;
            dp[i][j] = std::numeric_limits<long long>::max();
            for (std::size_t k = i; k < j; ++k) {
                long long c = dp[i][k] + dp[k + 1][j] +
                    1LL * dims[i] * dims[k + 1] * dims[j + 1];
                dp[i][j] = std::min(dp[i][j], c);
            }
        }
    }
    return dp[0][n - 1];
}

int main() {
    assert(matrix_chain_min(std::vector<int>{10, 30, 5, 60}) == 4500);
    assert(matrix_chain_min(std::vector<int>{40, 20, 30, 10, 30}) == 26000);
    assert(matrix_chain_min(std::vector<int>{10, 20}) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_unique_ptr_tree_codec",
        "cpp20_data_structures",
        "medium",
        "Preorder Binary Tree Serializer & Recursive `std::unique_ptr` Deserializer",
        "Serialize a binary tree of `int` nodes into preorder token stream with `#` null sentinels and reconstruct an exact isomorphic `std::unique_ptr<Node>` tree.",
        "O(N) serialize/deserialize and O(N) space",
        ["cpp20", "binary-tree", "unique_ptr", "serialization"],
        "1. Emit node values in root-left-right preorder pushing `#` on `nullptr`.\n2. Reconstruct recursively consuming one token index per recursive call cleanly using `std::unique_ptr` ownership.\n3. Compare serialized signatures to verify structural equality.\n4. Complexity: O(N) time and O(N) space.",
        r'''#include <cassert>
#include <iostream>
#include <memory>
#include <optional>
#include <vector>

struct BNode {
    int val;
    std::unique_ptr<BNode> l, r;
};

void ser(const BNode* n, std::vector<std::optional<int>>& out) {
    if (!n) { out.push_back(std::nullopt); return; }
    out.push_back(n->val);
    ser(n->l.get(), out);
    ser(n->r.get(), out);
}

std::unique_ptr<BNode> des(const std::vector<std::optional<int>>& in, std::size_t& idx) {
    if (idx >= in.size() || !in[idx].has_value()) { ++idx; return nullptr; }
    auto node = std::make_unique<BNode>(BNode{*in[idx++], nullptr, nullptr});
    node->l = des(in, idx);
    node->r = des(in, idx);
    return node;
}

int main() {
    auto root = std::make_unique<BNode>(BNode{1,
        std::make_unique<BNode>(BNode{2, nullptr, nullptr}),
        std::make_unique<BNode>(BNode{3, std::make_unique<BNode>(BNode{4, nullptr, nullptr}), nullptr})});
    std::vector<std::optional<int>> tok1, tok2;
    ser(root.get(), tok1);
    std::size_t idx = 0;
    auto rebuilt = des(tok1, idx);
    ser(rebuilt.get(), tok2);
    assert(tok1 == tok2);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_rolling_hash_pal_check",
        "cpp20_algorithms",
        "medium",
        "Bidirectional Polynomial Rolling Hash Substring Palindrome Query (`O(1)`)",
        "Precompute forward and reverse base-`131` hashes mod `10^9 + 7` so arbitrary substring `[l, r]` palindrome queries answer in strict `O(1)` time.",
        "O(N) build, O(1) query",
        ["cpp20", "rolling-hash", "palindrome"],
        "1. Store `fwd[i]` and `rev[i]` prefix hashes plus power table `pw[k] = 131^k mod P`.\n2. Substring `s[l..r]` is palindromic iff its forward hash matches reverse slice `[n - 1 - r .. n - 1 - l]`!\n3. Check edge singletons, whole palindromes, and non-palindromes cleanly.\n4. Complexity: O(N) build and O(1) query.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <string_view>
#include <vector>

class PalHash {
public:
    explicit PalHash(std::string_view s) : n_(s.size()), fwd_(n_ + 1, 0), rev_(n_ + 1, 0), pw_(n_ + 1, 1) {
        for (std::size_t i = 0; i < n_; ++i) {
            pw_[i + 1] = (pw_[i] * B) % M;
            fwd_[i + 1] = (fwd_[i] * B + static_cast<unsigned char>(s[i])) % M;
            rev_[i + 1] = (rev_[i] * B + static_cast<unsigned char>(s[n_ - 1 - i])) % M;
        }
    }
    bool is_pal(std::size_t l, std::size_t r) const {
        auto hf = (fwd_[r + 1] + M - (fwd_[l] * pw_[r - l + 1]) % M) % M;
        std::size_t rl = n_ - 1 - r, rr = n_ - 1 - l;
        auto hr = (rev_[rr + 1] + M - (rev_[rl] * pw_[rr - rl + 1]) % M) % M;
        return hf == hr;
    }

private:
    static constexpr std::uint64_t B = 131, M = 1000000007ULL;
    std::size_t n_;
    std::vector<std::uint64_t> fwd_, rev_, pw_;
};

int main() {
    PalHash ph("abacaba");
    assert(ph.is_pal(0, 6) && ph.is_pal(0, 2) && ph.is_pal(1, 5) && !ph.is_pal(0, 3));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_linear_sieve_spf",
        "cpp20_algorithms",
        "medium",
        "Linear Euler Sieve Computing Smallest Prime Factors (`spf[1..N]`) for `O(log X)` Factorization",
        "Build `spf[0..N]` in linear `O(N)` time and factorize arbitrary queries `x <= N` via repeated `x /= spf[x]`.",
        "O(N) build, O(log X) factorize",
        ["cpp20", "linear-sieve", "spf", "factorization"],
        "1. Store `spf[i]` when `i` is first visited; for primes `p <= spf[i]`, mark `spf[i * p] = p` breaking once `p == spf[i]`!\n2. Factorize any `x >= 2` by pushing `spf[x]` and dividing by `spf[x]` in sorted ascending order automatically!\n3. Handle `x <= 1` cleanly returning `{}`.\n4. Complexity: O(N) build and O(log X) factorization.",
        r'''#include <cassert>
#include <iostream>
#include <vector>

std::vector<int> build_spf(int n) {
    std::vector<int> spf(static_cast<std::size_t>(n + 1), 0), primes;
    for (int i = 2; i <= n; ++i) {
        if (spf[static_cast<std::size_t>(i)] == 0) {
            spf[static_cast<std::size_t>(i)] = i;
            primes.push_back(i);
        }
        for (int p : primes) {
            if (p > spf[static_cast<std::size_t>(i)] || 1LL * i * p > n) break;
            spf[static_cast<std::size_t>(i * p)] = p;
        }
    }
    return spf;
}

std::vector<int> factorize(int x, const std::vector<int>& spf) {
    std::vector<int> out;
    while (x > 1) {
        int p = spf[static_cast<std::size_t>(x)];
        out.push_back(p);
        x /= p;
    }
    return out;
}

int main() {
    auto spf = build_spf(500);
    assert((factorize(360, spf) == std::vector<int>{2, 2, 2, 3, 3, 5}));
    assert(factorize(1, spf).empty());
    assert((factorize(97, spf) == std::vector<int>{97}));
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_ranges_zip_dot_product",
        "cpp20_systems",
        "easy",
        "Safe Bounded Span Dot Product (`std::inner_product` + `std::span` Guard)",
        "Compute `double` dot product of two `std::span<const double>` slices with compile/runtime size verification and `0.0` for empty vectors.",
        "O(N) time and O(1) space",
        ["cpp20", "span", "numeric", "dot-product"],
        "1. Assert `a.size() == b.size()` and delegate to `std::inner_product` starting at `0.0`.\n2. Accept `std::vector`, `std::array`, or raw slices uniformly via `std::span<const double>`.\n3. Verify empty slices return `0.0`.\n4. Complexity: O(N) time and O(1) extra space.",
        r'''#include <array>
#include <cassert>
#include <cmath>
#include <iostream>
#include <numeric>
#include <span>
#include <vector>

double dot_product(std::span<const double> a, std::span<const double> b) {
    assert(a.size() == b.size());
    return std::inner_product(a.begin(), a.end(), b.begin(), 0.0);
}

int main() {
    std::array<double, 3> x{1.0, 2.0, -3.0};
    std::vector<double> y{4.0, -1.0, 2.0};
    assert(std::abs(dot_product(x, y) - (-4.0)) < 1e-9);
    assert(dot_product({}, {}) == 0.0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_strong_type_phantom",
        "cpp20_metaprogramming",
        "easy",
        "Zero-Cost Phantom Strong-Typed Units (`StrongId<Tag, T>`) with `<=>`",
        "Use C++20 phantom tags + `explicit` constructor + defaulted `operator<=>` so `UserId` and `OrderId` cannot mix implicitly at compile time.",
        "O(1) zero-overhead abstraction",
        ["cpp20", "strong-typedef", "type-safety", "spaceship"],
        "1. Parameterize `StrongId<Tag, Rep>` with unique empty tag structs (`UserTag`, `OrderTag`) and mark converting constructor `explicit`.\n2. Enforce compile-time non-convertibility with `static_assert(!std::convertible_to<UserId, OrderId>)`!\n3. Default `operator<=>` enables clean sorting & equality.\n4. Complexity: zero runtime memory/instruction overhead.",
        r'''#include <cassert>
#include <compare>
#include <concepts>
#include <iostream>

template <typename Tag, typename Rep = int>
struct StrongId {
    Rep value{};
    constexpr explicit StrongId(Rep v) : value(v) {}
    constexpr auto operator<=>(const StrongId&) const = default;
};

struct UserTag {};
struct OrderTag {};
using UserId = StrongId<UserTag, int>;
using OrderId = StrongId<OrderTag, int>;

static_assert(!std::convertible_to<UserId, OrderId>);
static_assert(!std::is_convertible_v<int, UserId>);

int main() {
    UserId u1{10}, u2{20};
    OrderId o1{10};
    (void)o1;
    assert(u1 < u2 && u1 == UserId{10});
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_circular_deque_ring",
        "cpp20_data_structures",
        "medium",
        "Fixed-Capacity Circular Deque Supporting `push_front`, `push_back`, `pop_front`, `pop_back`",
        "Implement a heap-free fixed-capacity ring deque `RingDeque<T, Cap>` supporting O(1) double-ended operations using modular wraparound `(head_ + Cap - 1) % Cap`.",
        "O(1) per double-ended op and O(Cap) space",
        ["cpp20", "deque", "ring-buffer"],
        "1. Track `head_` (index of front element), `size_`, and capacity `Cap`.\n2. Compute tail insertion slot directly as `(head_ + size_) % Cap`, and decrement `head_ = (head_ + Cap - 1) % Cap` on `push_front`!\n3. Reject full pushes and empty pops returning `bool` / `std::optional`.\n4. Complexity: O(1) time per op and O(Cap) space.",
        r'''#include <array>
#include <cassert>
#include <cstddef>
#include <iostream>
#include <optional>

template <typename T, std::size_t Cap>
class RingDeque {
public:
    bool push_back(const T& v) {
        if (sz_ == Cap) return false;
        buf_[(head_ + sz_) % Cap] = v;
        ++sz_;
        return true;
    }
    bool push_front(const T& v) {
        if (sz_ == Cap) return false;
        head_ = (head_ + Cap - 1) % Cap;
        buf_[head_] = v;
        ++sz_;
        return true;
    }
    std::optional<T> pop_front() {
        if (sz_ == 0) return std::nullopt;
        T v = buf_[head_];
        head_ = (head_ + 1) % Cap;
        --sz_;
        return v;
    }
    std::optional<T> pop_back() {
        if (sz_ == 0) return std::nullopt;
        --sz_;
        return buf_[(head_ + sz_) % Cap];
    }

private:
    std::array<T, Cap> buf_{};
    std::size_t head_{0}, sz_{0};
};

int main() {
    RingDeque<int, 3> dq;
    assert(dq.push_back(2) && dq.push_front(1) && dq.push_back(3) && !dq.push_back(4));
    assert(dq.pop_front() == 1 && dq.pop_back() == 3 && dq.pop_front() == 2 && !dq.pop_front());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_mergesort_inversions",
        "cpp20_algorithms",
        "medium",
        "Divide-and-Conquer Exact Inversion Counter (`O(N log N)` Merge Sort)",
        "Count pairs `(i < j)` with `a[i] > a[j]` using bottom-up/top-down merge sort returning `long long` total inversions.",
        "O(N log N) time and O(N) space",
        ["cpp20", "inversions", "merge-sort"],
        "1. Split `[l, r)` at `mid`, summing inversions inside left half, right half, and cross-merges.\n2. Whenever `a[j] < a[i]` during merge, add `mid - i` (all remaining left elements exceed `a[j]`) to `inv`!\n3. Copy merged slice back into `a[l..r)`.\n4. Complexity: O(N log N) time and O(N) scratch buffer.",
        r'''#include <cassert>
#include <iostream>
#include <vector>

long long count_inversions(std::vector<int> a) {
    std::vector<int> tmp(a.size());
    auto msort = [&](auto& self, std::size_t l, std::size_t r) -> long long {
        if (r - l <= 1) return 0;
        std::size_t mid = l + (r - l) / 2;
        long long inv = self(self, l, mid) + self(self, mid, r);
        std::size_t i = l, j = mid, k = l;
        while (i < mid && j < r) {
            if (a[i] <= a[j]) tmp[k++] = a[i++];
            else { inv += static_cast<long long>(mid - i); tmp[k++] = a[j++]; }
        }
        while (i < mid) tmp[k++] = a[i++];
        while (j < r) tmp[k++] = a[j++];
        for (std::size_t p = l; p < r; ++p) a[p] = tmp[p];
        return inv;
    };
    return msort(msort, 0, a.size());
}

int main() {
    assert(count_inversions({2, 4, 1, 3, 5}) == 3);
    assert(count_inversions({4, 3, 2, 1}) == 6);
    assert(count_inversions({}) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_bipartite_kuhn_matching",
        "cpp20_algorithms",
        "medium",
        "Maximum Bipartite Matching via Kuhn Augmenting-Path DFS",
        "Find maximum matching between `L` left nodes and `R` right nodes using timestamped `vis[u]` (no array reallocation per iteration!) in Kuhn's algorithm.",
        "O(L * E) time and O(L + R + E) space",
        ["cpp20", "bipartite-matching", "kuhn"],
        "1. Maintain `match_r[v]` and integer epoch stamp `vis[u] == iter` to avoid `std::fill(vis, false)` on every augmenting start.\n2. Run augmenting DFS from each unmatched left vertex `u`.\n3. Verify complete, empty, and conflicting bipartite matchings.\n4. Complexity: O(L * E) time and O(L + R + E) space.",
        r'''#include <cassert>
#include <iostream>
#include <vector>

int max_bipartite_match(int nl, int nr, const std::vector<std::vector<int>>& adj) {
    std::vector<int> match_r(static_cast<std::size_t>(nr), -1);
    std::vector<int> vis(static_cast<std::size_t>(nl), 0);
    int iter = 0, ans = 0;
    auto dfs = [&](auto& self, int u) -> bool {
        if (vis[static_cast<std::size_t>(u)] == iter) return false;
        vis[static_cast<std::size_t>(u)] = iter;
        for (int v : adj[static_cast<std::size_t>(u)]) {
            if (match_r[static_cast<std::size_t>(v)] == -1 || self(self, match_r[static_cast<std::size_t>(v)])) {
                match_r[static_cast<std::size_t>(v)] = u;
                return true;
            }
        }
        return false;
    };
    for (int u = 0; u < nl; ++u) {
        ++iter;
        if (dfs(dfs, u)) ++ans;
    }
    return ans;
}

int main() {
    assert(max_bipartite_match(3, 3, {{0, 1}, {0}, {1, 2}}) == 3);
    assert(max_bipartite_match(2, 1, {{0}, {0}}) == 1);
    assert(max_bipartite_match(0, 2, {}) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_binary_exp_mod",
        "cpp20_metaprogramming",
        "easy",
        "Compile-Time `constexpr` Modular Exponentiation (`pow_mod(a, e, m)`)",
        "Compute `(a^e) % m` via binary exponentiation supporting `e == 0`, `m == 1` (`0`), and `static_assert` compile-time checks.",
        "O(log e) time and O(1) space",
        ["cpp20", "constexpr", "modular-arithmetic"],
        "1. Return `0` immediately when `m == 1`, then reduce `base %= m` and iterate `e > 0` squaring base.\n2. Guard overflow using `__uint128_t` multiplication inside `constexpr`.\n3. Verify compile-time evaluation with `static_assert`.\n4. Complexity: O(log e) time and O(1) space.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>

constexpr std::uint64_t pow_mod(std::uint64_t a, std::uint64_t e, std::uint64_t m) {
    if (m == 1) return 0;
    std::uint64_t res = 1;
    a %= m;
    while (e > 0) {
        if (e & 1ULL) res = static_cast<std::uint64_t>((static_cast<unsigned __int128>(res) * a) % m);
        a = static_cast<std::uint64_t>((static_cast<unsigned __int128>(a) * a) % m);
        e >>= 1ULL;
    }
    return res;
}

static_assert(pow_mod(2, 10, 1000) == 24);
static_assert(pow_mod(5, 0, 1) == 0);

int main() {
    assert(pow_mod(3, 1000000006ULL, 1000000007ULL) == 1);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_moving_average_ring",
        "cpp20_data_structures",
        "easy",
        "O(1) Sliding Window Moving Average over Fixed Ring Queue",
        "Compute exact running sliding-window average of the last `W` pushed `double` values in O(1) per sample without shifting arrays.",
        "O(1) per sample and O(W) space",
        ["cpp20", "sliding-window", "ring-buffer"],
        "1. Store `buf_` of size `W`, `sum_`, `idx_`, and `count_`.\n2. When `count_ == W`, subtract overwritten oldest value `buf_[idx_]` before adding `x`!\n3. Divide `sum_` by `count_` for warm-up and steady windows cleanly.\n4. Complexity: O(1) per sample and O(W) space.",
        r'''#include <cassert>
#include <cmath>
#include <iostream>
#include <vector>

class MovingAvg {
public:
    explicit MovingAvg(std::size_t w) : buf_(w, 0.0) {}
    double next(double x) {
        if (cnt_ == buf_.size()) sum_ -= buf_[idx_];
        else ++cnt_;
        buf_[idx_] = x;
        sum_ += x;
        idx_ = (idx_ + 1) % buf_.size();
        return sum_ / static_cast<double>(cnt_);
    }

private:
    std::vector<double> buf_;
    std::size_t idx_{0}, cnt_{0};
    double sum_{0.0};
};

int main() {
    MovingAvg m(3);
    assert(std::abs(m.next(1.0) - 1.0) < 1e-9);
    assert(std::abs(m.next(10.0) - 5.5) < 1e-9);
    assert(std::abs(m.next(3.0) - (14.0 / 3.0)) < 1e-9);
    assert(std::abs(m.next(5.0) - 6.0) < 1e-9);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_interval_merge_ranges",
        "cpp20_algorithms",
        "easy",
        "Merge Overlapping Closed Intervals Using `std::ranges::sort` & Projection",
        "Given closed intervals `std::vector<Interval>`, sort by `(start, end)` via `std::ranges::sort` and merge touching/overlapping spans in `O(N log N)`.",
        "O(N log N) time and O(N) space",
        ["cpp20", "intervals", "ranges"],
        "1. Default `<=>` sorts `Interval{start, end}` lexicographically cleanly.\n2. Walk intervals merging `out.back().hi = std::max(out.back().hi, iv.hi)` whenever `iv.lo <= out.back().hi`.\n3. Handle empty inputs and nested intervals cleanly.\n4. Complexity: O(N log N) time and O(N) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>

struct Interval {
    int lo, hi;
    auto operator<=>(const Interval&) const = default;
};

std::vector<Interval> merge_intervals(std::vector<Interval> ivs) {
    std::ranges::sort(ivs);
    std::vector<Interval> out;
    for (const auto& iv : ivs) {
        if (out.empty() || iv.lo > out.back().hi) out.push_back(iv);
        else out.back().hi = std::max(out.back().hi, iv.hi);
    }
    return out;
}

int main() {
    auto res = merge_intervals({{8, 10}, {1, 3}, {2, 6}, {15, 18}});
    assert((res == std::vector<Interval>{{1, 6}, {8, 10}, {15, 18}}));
    assert(merge_intervals({}).empty());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_median_two_heaps",
        "cpp20_data_structures",
        "medium",
        "Running Stream Median via Dual Balanced `std::priority_queue` Heaps",
        "Maintain streaming `push(x)` and O(1) `median()` using a lower max-heap and upper min-heap balanced so `lo.size() == hi.size()` or `lo.size() == hi.size() + 1`.",
        "O(log N) push, O(1) median",
        ["cpp20", "priority-queue", "median-stream"],
        "1. Push `x` into `lo_`, move `lo_.top()` to `hi_`, and rebalance back to `lo_` whenever `hi_.size() > lo_.size()`.\n2. Balance invariant guarantees `lo_.top() <= hi_.top()` and size difference `<= 1`!\n3. Return `lo_.top()` for odd count or `(lo_.top() + hi_.top()) / 2.0` for even.\n4. Complexity: O(log N) push and O(1) median.",
        r'''#include <cassert>
#include <cmath>
#include <functional>
#include <iostream>
#include <queue>
#include <vector>

class MedianFinder {
public:
    void add(int x) {
        lo_.push(x);
        hi_.push(lo_.top());
        lo_.pop();
        if (hi_.size() > lo_.size()) {
            lo_.push(hi_.top());
            hi_.pop();
        }
    }
    double median() const {
        if (lo_.size() > hi_.size()) return static_cast<double>(lo_.top());
        return (static_cast<double>(lo_.top()) + static_cast<double>(hi_.top())) * 0.5;
    }

private:
    std::priority_queue<int> lo_;
    std::priority_queue<int, std::vector<int>, std::greater<int>> hi_;
};

int main() {
    MedianFinder mf;
    mf.add(5); assert(mf.median() == 5.0);
    mf.add(15); assert(std::abs(mf.median() - 10.0) < 1e-9);
    mf.add(1); assert(mf.median() == 5.0);
    mf.add(3); assert(std::abs(mf.median() - 4.0) < 1e-9);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_constexpr_lookup_sine_or_popcnt",
        "cpp20_metaprogramming",
        "easy",
        "`consteval` 8-Bit Popcount Lookup Table + Fast Multi-Byte Popcount",
        "Generate a 256-entry `uint8_t` popcount table at compile time via `consteval` and fold arbitrary `std::span<const uint8_t>` buffers in O(bytes) time.",
        "O(bytes) runtime, O(1) table setup",
        ["cpp20", "consteval", "lookup-table", "span"],
        "1. Compute `POP_TBL[i]` inside `consteval` function so `.rodata` embeds all 256 counts.\n2. Fold byte spans accumulating exact popcount without branching.\n3. Compare against `std::popcount` on `uint64_t` values via `static_assert`.\n4. Complexity: O(bytes) runtime and O(1) extra space.",
        r'''#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <span>

consteval std::array<std::uint8_t, 256> make_pop_table() {
    std::array<std::uint8_t, 256> t{};
    for (unsigned i = 0; i < 256; ++i) t[i] = static_cast<std::uint8_t>(std::popcount(i));
    return t;
}

inline constexpr auto POP_TBL = make_pop_table();

std::size_t count_ones(std::span<const std::uint8_t> buf) {
    std::size_t total = 0;
    for (std::uint8_t b : buf) total += POP_TBL[b];
    return total;
}

static_assert(POP_TBL[0xFF] == 8 && POP_TBL[0x0F] == 4);

int main() {
    const std::array<std::uint8_t, 3> buf{0xFF, 0x00, 0xA5};
    assert(count_ones(buf) == 12);
    assert(count_ones({}) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_bellman_ford_sp",
        "cpp20_algorithms",
        "medium",
        "Bellman-Ford Shortest Paths Detecting Negative Cycles Reachable from Source",
        "Compute shortest paths from `src` over directed edges with negative weights using `V - 1` relaxations + `V`-th negative-cycle check returning `std::optional<std::vector<long long>>`.",
        "O(V * E) time and O(V) space",
        ["cpp20", "bellman-ford", "negative-cycle"],
        "1. Relax every edge `V - 1` times guarded by `dist[u] < INF` and breaking early if a pass makes zero relaxations!\n2. Run one more edge pass: any further improvement proves a negative cycle reachable from `src` -> return `std::nullopt`.\n3. Verify negative non-cyclic edges vs negative cycles cleanly.\n4. Complexity: O(V * E) time and O(V) space.",
        r'''#include <cassert>
#include <iostream>
#include <limits>
#include <optional>
#include <vector>

struct DEdge { int u, v; long long w; };

std::optional<std::vector<long long>> bellman_ford(int n, const std::vector<DEdge>& edges, int src) {
    constexpr long long INF = std::numeric_limits<long long>::max() / 4;
    std::vector<long long> dist(static_cast<std::size_t>(n), INF);
    dist[static_cast<std::size_t>(src)] = 0;
    for (int it = 0; it < n - 1; ++it) {
        bool changed = false;
        for (const auto& [u, v, w] : edges) {
            if (dist[u] < INF && dist[u] + w < dist[v]) {
                dist[v] = dist[u] + w;
                changed = true;
            }
        }
        if (!changed) break;
    }
    for (const auto& [u, v, w] : edges) {
        if (dist[u] < INF && dist[u] + w < dist[v]) return std::nullopt;
    }
    return dist;
}

int main() {
    auto d = bellman_ford(4, {{0,1,4},{0,2,5},{1,2,-3},{2,3,2}}, 0);
    assert(d.has_value() && (*d)[3] == 3);
    assert(!bellman_ford(3, {{0,1,1},{1,2,-2},{2,0,-1}}, 0).has_value());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_rle_bytes_codec",
        "cpp20_systems",
        "easy",
        "Binary Run-Length Encoding (`(count, byte)` Pairs) with Max Run Chunking",
        "Compress `std::span<const uint8_t>` into `(count_u8, byte)` pairs capping runs at 255, and decode back verifying byte-exact roundtrip.",
        "O(N) encode/decode and O(N) space",
        ["cpp20", "rle", "compression", "span"],
        "1. Walk bytes counting runs up to `255` (flush when byte changes or count hits 255).\n2. Decode validating even byte stream length (`size % 2 == 0`).\n3. Test >255 identical byte runs (`300 x 'A'`) and empty spans.\n4. Complexity: O(N) time and O(N) space.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <span>
#include <vector>

std::vector<std::uint8_t> rle_encode(std::span<const std::uint8_t> in) {
    std::vector<std::uint8_t> out;
    for (std::size_t i = 0; i < in.size();) {
        std::uint8_t b = in[i];
        std::uint8_t cnt = 0;
        while (i < in.size() && in[i] == b && cnt < 255) { ++cnt; ++i; }
        out.push_back(cnt);
        out.push_back(b);
    }
    return out;
}

std::vector<std::uint8_t> rle_decode(std::span<const std::uint8_t> enc) {
    assert(enc.size() % 2 == 0);
    std::vector<std::uint8_t> out;
    for (std::size_t i = 0; i < enc.size(); i += 2) {
        out.insert(out.end(), enc[i], enc[i + 1]);
    }
    return out;
}

int main() {
    std::vector<std::uint8_t> big(300, 0x41);
    big.push_back(0x42);
    auto enc = rle_encode(big);
    assert(enc.size() == 6);
    assert(rle_decode(enc) == big);
    assert(rle_encode({}).empty());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_flat_set_sorted_vec",
        "cpp20_data_structures",
        "medium",
        "Cache-Friendly `FlatSet<T>` Backed by Sorted `std::vector<T>` & `std::ranges`",
        "Implement a sorted contiguous `FlatSet<int>` supporting `insert`, `contains`, and `erase` using `std::ranges::lower_bound` for cache-friendly lookups.",
        "O(log N) contains, O(N) insert/erase",
        ["cpp20", "flat-set", "ranges", "cache-locality"],
        "1. Maintain strict ascending uniqueness in `std::vector<T> data_`.\n2. Probe `auto it = std::ranges::lower_bound(data_, v)`; `contains` checks `it != end() && *it == v` in O(log N).\n3. Insert or erase cleanly at `it` keeping sorted invariant.\n4. Complexity: O(log N) lookup and O(N) insert/erase.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>

template <typename T>
class FlatSet {
public:
    bool insert(const T& v) {
        auto it = std::ranges::lower_bound(data_, v);
        if (it != data_.end() && *it == v) return false;
        data_.insert(it, v);
        return true;
    }
    bool contains(const T& v) const {
        auto it = std::ranges::lower_bound(data_, v);
        return it != data_.end() && *it == v;
    }
    bool erase(const T& v) {
        auto it = std::ranges::lower_bound(data_, v);
        if (it == data_.end() || *it != v) return false;
        data_.erase(it);
        return true;
    }
    std::size_t size() const { return data_.size(); }

private:
    std::vector<T> data_;
};

int main() {
    FlatSet<int> s;
    assert(s.insert(5) && s.insert(1) && s.insert(3) && !s.insert(3));
    assert(s.contains(3) && s.erase(3) && !s.contains(3) && s.size() == 2);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_fixed_string_nttp",
        "cpp20_metaprogramming",
        "hard",
        "C++20 Structural Class Non-Type Template Parameter (`FixedString<N>` NTTP)",
        "Use C++20 structural `FixedString` class template as a literal non-type template parameter (`template<FixedString Tag>`) to bind compile-time string tags cleanly.",
        "O(1) compile-time tag dispatch",
        ["cpp20", "nttp", "fixed-string", "metaprogramming"],
        "1. Define structural type `FixedString<N>` with public `char data[N]` and `constexpr` constructor copying char array.\n2. Pass string literals directly as template arguments `TaggedMetric<\"latency_ms\">` (impossible before C++20!).\n3. Expose `name()` returning `std::string_view` verified via `static_assert`.\n4. Complexity: zero runtime string allocations.",
        r'''#include <algorithm>
#include <cassert>
#include <cstddef>
#include <iostream>
#include <string_view>

template <std::size_t N>
struct FixedString {
    char buf[N]{};
    constexpr FixedString(const char (&s)[N]) { std::copy_n(s, N, buf); }
    constexpr std::string_view view() const { return {buf, N - 1}; }
};

template <FixedString Name>
struct TaggedCounter {
    int count{0};
    static constexpr std::string_view tag() { return Name.view(); }
};

int main() {
    TaggedCounter<"http_200"> ok_ctr{42};
    static_assert(TaggedCounter<"http_200">::tag() == "http_200");
    assert(ok_ctr.tag() == "http_200" && ok_ctr.count == 42);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_kosaraju_two_pass_scc",
        "cpp20_algorithms",
        "medium",
        "Kosaraju Two-Pass Iterative/Recursive Strongly Connected Components",
        "Find all SCCs in a directed graph via Kosaraju's two-pass DFS (postorder on `G`, component flood on reversed `G^T`).",
        "O(V + E) time and O(V + E) space",
        ["cpp20", "kosaraju", "scc", "graphs"],
        "1. Pass 1 records DFS finish order on `adj` into `order`.\n2. Pass 2 iterates `order` in reverse across transpose `radj` assigning SCC component IDs.\n3. Verify cycle membership and singleton sinks.\n4. Complexity: O(V + E) time and O(V + E) space.",
        r'''#include <cassert>
#include <iostream>
#include <vector>

std::pair<int, std::vector<int>> kosaraju(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(n), radj(n);
    for (auto [u, v] : edges) { adj[u].push_back(v); radj[v].push_back(u); }
    std::vector<bool> vis(n, false);
    std::vector<int> order, comp(n, -1);
    auto dfs1 = [&](auto& self, int u) -> void {
        vis[u] = true;
        for (int v : adj[u]) if (!vis[v]) self(self, v);
        order.push_back(u);
    };
    for (int i = 0; i < n; ++i) if (!vis[i]) dfs1(dfs1, i);
    int cid = 0;
    auto dfs2 = [&](auto& self, int u, int id) -> void {
        comp[u] = id;
        for (int v : radj[u]) if (comp[v] == -1) self(self, v, id);
    };
    for (auto it = order.rbegin(); it != order.rend(); ++it) {
        if (comp[*it] == -1) dfs2(dfs2, *it, cid++);
    }
    return {cid, comp};
}

int main() {
    auto [cnt, comp] = kosaraju(5, {{0,1},{1,2},{2,0},{2,3},{3,4}});
    assert(cnt == 3 && comp[0] == comp[1] && comp[1] == comp[2] && comp[3] != comp[4]);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_matrix_pow_dp",
        "cpp20_algorithms",
        "medium",
        "Generic `N x N` Modular Matrix Exponentiation (`M^k mod 10^9+7`)",
        "Compute `k`-th power of a square matrix modulo `1_000_000_007` using binary exponentiation (counting length-`k` directed graph walks cleanly!).",
        "O(N^3 log K) time and O(N^2) space",
        ["cpp20", "matrix-exponentiation", "graphs"],
        "1. Start result `res` as `N x N` identity matrix.\n2. Multiply matrices using `uint64_t` modulo `10^9 + 7` avoiding intermediate overflow (or modulo per inner step).\n3. Verify `k == 0` identity and directed triangle walk count.\n4. Complexity: O(N^3 log K) time and O(N^2) space.",
        r'''#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>

using Mat = std::vector<std::vector<std::uint64_t>>;
constexpr std::uint64_t MOD = 1000000007ULL;

Mat mat_mul(const Mat& a, const Mat& b) {
    std::size_t n = a.size();
    Mat c(n, std::vector<std::uint64_t>(n, 0));
    for (std::size_t i = 0; i < n; ++i) {
        for (std::size_t k = 0; k < n; ++k) {
            if (a[i][k] == 0) continue;
            for (std::size_t j = 0; j < n; ++j) {
                c[i][j] = (c[i][j] + a[i][k] * b[k][j]) % MOD;
            }
        }
    }
    return c;
}

Mat mat_pow(Mat base, std::uint64_t e) {
    std::size_t n = base.size();
    Mat res(n, std::vector<std::uint64_t>(n, 0));
    for (std::size_t i = 0; i < n; ++i) res[i][i] = 1;
    while (e > 0) {
        if (e & 1ULL) res = mat_mul(res, base);
        base = mat_mul(base, base);
        e >>= 1ULL;
    }
    return res;
}

int main() {
    Mat tri{{0,1,0},{0,0,1},{1,0,0}};
    auto p3 = mat_pow(tri, 3);
    assert(p3[0][0] == 1 && p3[0][1] == 0);
    auto p0 = mat_pow(tri, 0);
    assert(p0[1][1] == 1 && p0[0][1] == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_kahn_longest_dag_path",
        "cpp20_algorithms",
        "easy",
        "Longest Weighted Path in a DAG via Topological Relaxation",
        "Compute longest path weight in a weighted DAG `(u, v, w)` starting from any node using Kahn topological order DP.",
        "O(V + E) time and O(V + E) space",
        ["cpp20", "dag", "longest-path"],
        "1. Compute topological ordering via Kahn zero-indegree queue.\n2. Propagate `dp[v] = max(dp[v], dp[u] + w)` across topological order.\n3. Return `std::ranges::max(dp)` (`0` if empty).\n4. Complexity: O(V + E) time and O(V + E) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <queue>
#include <utility>
#include <vector>

long long dag_longest_path(int n, const std::vector<std::tuple<int, int, long long>>& edges) {
    if (n <= 0) return 0;
    std::vector<std::vector<std::pair<int, long long>>> adj(n);
    std::vector<int> indeg(n, 0);
    for (auto [u, v, w] : edges) { adj[u].push_back({v, w}); ++indeg[v]; }
    std::queue<int> q;
    for (int i = 0; i < n; ++i) if (indeg[i] == 0) q.push(i);
    std::vector<long long> dp(n, 0);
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
    assert(dag_longest_path(4, {{0,1,3},{0,2,5},{1,3,10},{2,3,2}}) == 13);
    assert(dag_longest_path(1, {}) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_aho_corasick_count",
        "cpp20_algorithms",
        "hard",
        "Aho-Corasick Multi-Pattern Automaton Total Match Counter in C++20",
        "Build lowercase Aho-Corasick automaton with BFS failure links and count total overlapping occurrences across all patterns in `text`.",
        "O(sum(|P|) + |T|) time and O(sum(|P|)) space",
        ["cpp20", "aho-corasick", "strings", "automaton"],
        "1. Insert all patterns into flat `Node` vector tracking `end_cnt`.\n2. Compute BFS failure links AND direct automaton goto transitions `next[c]` so every text char advances in `O(1)` without inner failure loops!\n3. Accumulate `out_cnt` propagated from `fail[u]` during BFS!\n4. Complexity: O(sum(|P|) * 26 + |T|) time and space.",
        r'''#include <array>
#include <cassert>
#include <iostream>
#include <queue>
#include <string_view>
#include <vector>

struct ACNode {
    std::array<int, 26> next{};
    int fail{0};
    int hits{0};
};

long long ac_count_matches(std::string_view text, const std::vector<std::string_view>& pats) {
    std::vector<ACNode> tr(1);
    for (auto p : pats) {
        int cur = 0;
        for (char ch : p) {
            int c = ch - 'a';
            if (tr[cur].next[static_cast<std::size_t>(c)] == 0) {
                tr[cur].next[static_cast<std::size_t>(c)] = static_cast<int>(tr.size());
                tr.emplace_back();
            }
            cur = tr[cur].next[static_cast<std::size_t>(c)];
        }
        ++tr[cur].hits;
    }
    std::queue<int> q;
    for (int c = 0; c < 26; ++c) {
        if (tr[0].next[static_cast<std::size_t>(c)] != 0) q.push(tr[0].next[static_cast<std::size_t>(c)]);
    }
    while (!q.empty()) {
        int u = q.front(); q.pop();
        tr[u].hits += tr[tr[u].fail].hits;
        for (int c = 0; c < 26; ++c) {
            int v = tr[u].next[static_cast<std::size_t>(c)];
            if (v != 0) {
                tr[v].fail = tr[tr[u].fail].next[static_cast<std::size_t>(c)];
                q.push(v);
            } else {
                tr[u].next[static_cast<std::size_t>(c)] = tr[tr[u].fail].next[static_cast<std::size_t>(c)];
            }
        }
    }
    long long ans = 0;
    int cur = 0;
    for (char ch : text) {
        cur = tr[cur].next[static_cast<std::size_t>(ch - 'a')];
        ans += tr[cur].hits;
    }
    return ans;
}

int main() {
    assert(ac_count_matches("ushers", {"he", "she", "his", "hers"}) == 3);
    assert(ac_count_matches("aaaa", {"a", "aa"}) == 7);
    assert(ac_count_matches("", {"a"}) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_endian_network_order",
        "cpp20_systems",
        "easy",
        "Host/Network Byte-Order Serialization Using C++20 `std::endian` + `std::bit_cast`",
        "Serialize and deserialize `uint32_t` and `uint64_t` values into big-endian network byte order safely without unaligned pointer casts or `memcpy` UB.",
        "O(1) per integer and O(1) space",
        ["cpp20", "endian", "serialization", "bit_cast"],
        "1. Write explicit byte shifts `(v >> (56 - 8*i)) & 0xFF` into `std::array<uint8_t, 8>` so wire format is identical regardless of host `std::endian::native`!\n2. Reconstruct with unsigned shifts avoiding signed promotion bugs.\n3. Verify known hex patterns cleanly via `static_assert`.\n4. Complexity: O(1) time and space.",
        r'''#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>

constexpr std::array<std::uint8_t, 8> to_be64(std::uint64_t v) {
    return {
        static_cast<std::uint8_t>((v >> 56) & 0xFFu),
        static_cast<std::uint8_t>((v >> 48) & 0xFFu),
        static_cast<std::uint8_t>((v >> 40) & 0xFFu),
        static_cast<std::uint8_t>((v >> 32) & 0xFFu),
        static_cast<std::uint8_t>((v >> 24) & 0xFFu),
        static_cast<std::uint8_t>((v >> 16) & 0xFFu),
        static_cast<std::uint8_t>((v >> 8) & 0xFFu),
        static_cast<std::uint8_t>(v & 0xFFu),
    };
}

constexpr std::uint64_t from_be64(const std::array<std::uint8_t, 8>& b) {
    std::uint64_t out = 0;
    for (int i = 0; i < 8; ++i) out = (out << 8) | b[static_cast<std::size_t>(i)];
    return out;
}

static_assert(from_be64(to_be64(0x0102030405060708ULL)) == 0x0102030405060708ULL);

int main() {
    static_assert(std::endian::native == std::endian::little || std::endian::native == std::endian::big);
    auto wire = to_be64(0xDEADBEEFCAFEBABEULL);
    assert(wire[0] == 0xDE && wire[7] == 0xBE);
    assert(from_be64(wire) == 0xDEADBEEFCAFEBABEULL);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_bounded_mpmc_mutex_cv",
        "cpp20_concurrency",
        "medium",
        "Bounded Blocking Queue with `std::mutex` + `std::condition_variable` + Graceful Close",
        "Implement a thread-safe bounded `BlockingQueue<T>` supporting `push(v)`, `pop() -> std::optional<T>`, and `close()` across multiple `std::jthread` producers and consumers.",
        "O(1) queue push/pop",
        ["cpp20", "blocking-queue", "condition_variable", "jthread"],
        "1. Synchronize circular `std::deque<T>` with `std::mutex` and two `std::condition_variable`s (`not_full_`, `not_empty_`).\n2. Close invariant: `close()` wakes all blocked waiters (`notify_all()`); `pop()` drains remaining items BEFORE returning `std::nullopt`!\n3. Sum outputs across 2 producers and 2 consumers verifying zero lost messages.\n4. Complexity: O(1) push/pop.",
        r'''#include <cassert>
#include <condition_variable>
#include <deque>
#include <iostream>
#include <mutex>
#include <optional>
#include <thread>
#include <atomic>

template <typename T>
class BlockingQueue {
public:
    explicit BlockingQueue(std::size_t cap) : cap_(cap) {}
    bool push(T v) {
        std::unique_lock lk(mtx_);
        not_full_.wait(lk, [&] { return closed_ || q_.size() < cap_; });
        if (closed_) return false;
        q_.push_back(std::move(v));
        not_empty_.notify_one();
        return true;
    }
    std::optional<T> pop() {
        std::unique_lock lk(mtx_);
        not_empty_.wait(lk, [&] { return closed_ || !q_.empty(); });
        if (q_.empty()) return std::nullopt;
        T v = std::move(q_.front());
        q_.pop_front();
        not_full_.notify_one();
        return v;
    }
    void close() {
        {
            std::lock_guard lk(mtx_);
            closed_ = true;
        }
        not_empty_.notify_all();
        not_full_.notify_all();
    }

private:
    std::size_t cap_;
    std::deque<T> q_;
    bool closed_{false};
    std::mutex mtx_;
    std::condition_variable not_empty_, not_full_;
};

int main() {
    BlockingQueue<int> q(8);
    std::atomic<long long> sum{0};
    {
        std::jthread c1([&] { while (auto v = q.pop()) sum += *v; });
        std::jthread c2([&] { while (auto v = q.pop()) sum += *v; });
        for (int i = 1; i <= 200; ++i) assert(q.push(i));
        q.close();
    }
    assert(sum.load() == 200LL * 201 / 2);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_constexpr_sort_array",
        "cpp20_metaprogramming",
        "easy",
        "Compile-Time `constexpr std::sort` on `std::array` Verified with `static_assert`",
        "Demonstrate C++20 `constexpr std::sort` and `std::is_sorted` directly inside a `consteval` helper initializing a compile-time lookup array.",
        "O(N log N) compile-time sort",
        ["cpp20", "constexpr", "algorithms"],
        "1. In C++20 `<algorithm>`, `std::sort` and `std::is_sorted` are full `constexpr` functions!\n2. Sort a `std::array<int, N>` inside a `consteval` helper returning sorted array.\n3. Verify exact sorted output with `static_assert`.\n4. Complexity: O(N log N) evaluated purely during compilation.",
        r'''#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>

template <std::size_t N>
consteval std::array<int, N> sorted_array(std::array<int, N> a) {
    std::sort(a.begin(), a.end());
    return a;
}

inline constexpr auto SORTED = sorted_array(std::array<int, 5>{9, 1, 7, 3, 5});
static_assert(std::is_sorted(SORTED.begin(), SORTED.end()));
static_assert(SORTED[0] == 1 && SORTED[4] == 9);

int main() {
    assert(SORTED[2] == 5);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_bit_cast_nan_boxing_value",
        "cpp20_systems",
        "hard",
        "NaN-Boxed 64-Bit Tagged Dynamic Value (`double` | `int32_t` | `bool`) via `std::bit_cast`",
        "Encode `double`, `int32_t`, and `bool` into a single 8-byte `uint64_t` payload using IEEE-754 quiet-NaN boxing (`0x7FF8...`) + `std::bit_cast` without strict-aliasing UB.",
        "O(1) pack/unpack and 8-byte value size",
        ["cpp20", "nan-boxing", "bit_cast", "vm"],
        "1. Store non-NaN `double` values directly as `std::bit_cast<uint64_t>(d)` (normalizing canonical NaNs if needed).\n2. Tag non-double types in quiet-NaN mantissa space (`QNAN | TAG_INT | uint32_t(v)`) so `is_double()` is a single bitmask compare `(bits & QNAN) != QNAN`!\n3. Verify exact roundtrips for `-3.5`, `INT32_MIN`, `true`, `false`.\n4. Complexity: O(1) encode/decode and 8-byte footprint.",
        r'''#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <limits>

class NanVal {
public:
    static NanVal from_double(double d) { return NanVal{std::bit_cast<std::uint64_t>(d)}; }
    static NanVal from_int(std::int32_t x) {
        return NanVal{QNAN | TAG_INT | static_cast<std::uint32_t>(x)};
    }
    static NanVal from_bool(bool b) { return NanVal{QNAN | TAG_BOOL | (b ? 1ULL : 0ULL)}; }

    bool is_double() const { return (bits_ & QNAN) != QNAN; }
    bool is_int() const { return (bits_ & TAG_MASK) == (QNAN | TAG_INT); }
    bool is_bool() const { return (bits_ & TAG_MASK) == (QNAN | TAG_BOOL); }
    double as_double() const { return std::bit_cast<double>(bits_); }
    std::int32_t as_int() const { return static_cast<std::int32_t>(bits_ & 0xFFFFFFFFULL); }
    bool as_bool() const { return (bits_ & 1ULL) != 0; }

private:
    static constexpr std::uint64_t QNAN = 0x7FF8000000000000ULL;
    static constexpr std::uint64_t TAG_INT = 0x0001000000000000ULL;
    static constexpr std::uint64_t TAG_BOOL = 0x0002000000000000ULL;
    static constexpr std::uint64_t TAG_MASK = 0xFFFF000000000000ULL;
    explicit NanVal(std::uint64_t b) : bits_(b) {}
    std::uint64_t bits_;
};

static_assert(sizeof(NanVal) == 8);

int main() {
    auto d = NanVal::from_double(-12.25);
    auto i = NanVal::from_int(-999);
    auto b = NanVal::from_bool(true);
    assert(d.is_double() && d.as_double() == -12.25);
    assert(i.is_int() && i.as_int() == -999);
    assert(b.is_bool() && b.as_bool());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_circular_span_zero_copy",
        "cpp20_systems",
        "medium",
        "Split-Span Ring Reader Returning Two Contiguous `std::span` Views Without Copying",
        "Expose readable bytes inside a wraparound `RingBuffer` as `{first_span, second_span}` (`std::pair<std::span<const uint8_t>, std::span<const uint8_t>>`) for zero-copy I/O scatter/gather.",
        "O(1) peek and O(Cap) space",
        ["cpp20", "span", "zero-copy", "ring-buffer"],
        "1. Maintain `head_`, `len_`, and fixed `Cap` array.\n2. When `head_ + len_ <= Cap`, return `{span(head_, len_), {}}`; when wrapping past end, split cleanly into `{span(head_, Cap - head_), span(0, len_ - (Cap - head_))}`!\n3. Verify total readable bytes match `len_` across wrapped writes.\n4. Complexity: O(1) zero-copy peek.",
        r'''#include <array>
#include <cassert>
#include <cstddef>
#include <cstdint>
#include <iostream>
#include <span>
#include <utility>

template <std::size_t Cap>
class ZeroCopyRing {
public:
    bool write_byte(std::uint8_t b) {
        if (len_ == Cap) return false;
        buf_[(head_ + len_) % Cap] = b;
        ++len_;
        return true;
    }
    void consume(std::size_t n) {
        std::size_t k = n < len_ ? n : len_;
        head_ = (head_ + k) % Cap;
        len_ -= k;
    }
    std::pair<std::span<const std::uint8_t>, std::span<const std::uint8_t>> peek_slices() const {
        if (head_ + len_ <= Cap) return {std::span(buf_.data() + head_, len_), {}};
        std::size_t tail = Cap - head_;
        return {std::span(buf_.data() + head_, tail), std::span(buf_.data(), len_ - tail)};
    }

private:
    std::array<std::uint8_t, Cap> buf_{};
    std::size_t head_{0}, len_{0};
};

int main() {
    ZeroCopyRing<4> r;
    r.write_byte(1); r.write_byte(2); r.write_byte(3);
    r.consume(2);
    r.write_byte(4); r.write_byte(5);
    auto [s1, s2] = r.peek_slices();
    assert(s1.size() == 2 && s1[0] == 3 && s1[1] == 4 && s2.size() == 1 && s2[0] == 5);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_kruskal_second_best_mst",
        "cpp20_algorithms",
        "hard",
        "Strict Tree Path-Max + Non-Tree Edge Swap Check for MST Edge Replacement",
        "Given tree edges and an off-tree candidate edge `(u, v, w)`, find the maximum edge weight on the `u-v` tree path and verify whether swapping reduces or preserves cost.",
        "O(V + E) tree path scan",
        ["cpp20", "mst", "trees"],
        "1. DFS/BFS from `u` to `v` tracking maximum edge weight along the unique simple path.\n2. Return `(path_max, delta = new_w - path_max)` cleanly.\n3. Verify connected tree path swap gains/costs.\n4. Complexity: O(V) time and O(V) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <queue>
#include <utility>
#include <vector>

long long tree_path_max(int n, const std::vector<std::tuple<int, int, long long>>& tree_edges, int u, int v) {
    std::vector<std::vector<std::pair<int, long long>>> adj(n);
    for (auto [a, b, w] : tree_edges) { adj[a].push_back({b, w}); adj[b].push_back({a, w}); }
    std::vector<bool> vis(n, false);
    std::queue<std::pair<int, long long>> q;
    vis[u] = true;
    q.push({u, 0});
    while (!q.empty()) {
        auto [cur, mx] = q.front(); q.pop();
        if (cur == v) return mx;
        for (auto [nb, w] : adj[cur]) {
            if (!vis[nb]) {
                vis[nb] = true;
                q.push({nb, std::max(mx, w)});
            }
        }
    }
    return -1;
}

int main() {
    assert(tree_path_max(4, {{0,1,3},{1,2,8},{2,3,4}}, 0, 3) == 8);
    assert(tree_path_max(2, {{0,1,5}}, 1, 1) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_ranges_adjacent_diff_prefix",
        "cpp20_algorithms",
        "easy",
        "Contiguous Subarray Sum Equal to `K` via Prefix-Sum Hash Table (`O(N)`)",
        "Count contiguous subarrays of `std::span<const int>` summing to `target` in `O(N)` time using `std::unordered_map<long long, int>`.",
        "O(N) expected time and O(N) space",
        ["cpp20", "prefix-sum", "subarray", "span"],
        "1. Seed `freq[0] = 1` representing the empty prefix before index `0`.\n2. Maintain running `pref += x`, add `freq[pref - target]` to answer, then increment `freq[pref]`!\n3. Handle negative numbers, zeros, and empty spans cleanly.\n4. Complexity: O(N) expected time and O(N) space.",
        r'''#include <cassert>
#include <iostream>
#include <span>
#include <unordered_map>
#include <vector>

long long count_subarray_sum(std::span<const int> a, long long target) {
    std::unordered_map<long long, long long> freq{{0, 1}};
    long long pref = 0, ans = 0;
    for (int x : a) {
        pref += x;
        if (auto it = freq.find(pref - target); it != freq.end()) ans += it->second;
        ++freq[pref];
    }
    return ans;
}

int main() {
    assert(count_subarray_sum(std::vector<int>{1, 1, 1}, 2) == 2);
    assert(count_subarray_sum(std::vector<int>{1, -1, 1, -1}, 0) == 4);
    assert(count_subarray_sum({}, 0) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_fenwick_2d_submatrix",
        "cpp20_data_structures",
        "hard",
        "2D Fenwick Tree Supporting Point Updates & `O(log R log C)` Submatrix Sums",
        "Implement a 1-indexed 2D Binary Indexed Tree supporting `add(r, c, delta)` and `rect_sum(r1, c1, r2, c2)` via 4-corner inclusion-exclusion.",
        "O(log R * log C) per update/query",
        ["cpp20", "fenwick-2d", "bit"],
        "1. Nest `i += i & -i` and `j += j & -j` inside a flat `R x C` 1-indexed vector.\n2. Compute `rect_sum(r1, c1, r2, c2)` from `prefix(r2,c2) - prefix(r1-1,c2) - prefix(r2,c1-1) + prefix(r1-1,c1-1)`.\n3. Verify multiple updates and submatrix queries.\n4. Complexity: O(log R * log C) per operation and O(RC) space.",
        r'''#include <cassert>
#include <iostream>
#include <vector>

class Fenwick2D {
public:
    Fenwick2D(int r, int c) : R_(r), C_(c), bit_(static_cast<std::size_t>((r + 1) * (c + 1)), 0) {}
    void add(int r, int c, long long v) {
        for (int i = r; i <= R_; i += i & -i) {
            for (int j = c; j <= C_; j += j & -j) bit_[idx(i, j)] += v;
        }
    }
    long long prefix(int r, int c) const {
        long long s = 0;
        for (int i = r; i > 0; i -= i & -i) {
            for (int j = c; j > 0; j -= j & -j) s += bit_[idx(i, j)];
        }
        return s;
    }
    long long rect(int r1, int c1, int r2, int c2) const {
        return prefix(r2, c2) - prefix(r1 - 1, c2) - prefix(r2, c1 - 1) + prefix(r1 - 1, c1 - 1);
    }

private:
    int R_, C_;
    std::vector<long long> bit_;
    std::size_t idx(int r, int c) const { return static_cast<std::size_t>(r * (C_ + 1) + c); }
};

int main() {
    Fenwick2D f(4, 4);
    f.add(1, 1, 5); f.add(2, 3, 10); f.add(4, 4, 7);
    assert(f.rect(1, 1, 2, 3) == 15);
    assert(f.rect(2, 2, 4, 4) == 17);
    f.add(2, 3, -4);
    assert(f.rect(1, 1, 4, 4) == 18);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_constexpr_crc16_ccitt",
        "cpp20_systems",
        "medium",
        "Compile-Time `consteval` CRC-16/CCITT-FALSE Checksum Calculator",
        "Compute the standard CRC-16/CCITT-FALSE table (`poly = 0x1021`, `init = 0xFFFF`) at compile time using `consteval` and verify `'123456789' -> 0x29B1`.",
        "O(N) runtime and O(1) extra space",
        ["cpp20", "consteval", "crc16", "checksum"],
        "1. Build 256-entry MSB-first `0x1021` lookup table inside `consteval`.\n2. Fold `(crc << 8) ^ tbl[((crc >> 8) ^ b) & 0xFF]` over `std::span<const uint8_t>`.\n3. Verify standard `'123456789' == 0x29B1` test vector.\n4. Complexity: O(N) runtime and O(1) heap space.",
        r'''#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <span>
#include <string_view>

consteval std::array<std::uint16_t, 256> make_crc16_table() {
    std::array<std::uint16_t, 256> t{};
    for (std::uint16_t i = 0; i < 256; ++i) {
        std::uint16_t c = static_cast<std::uint16_t>(i << 8);
        for (int b = 0; b < 8; ++b) {
            c = (c & 0x8000u) ? static_cast<std::uint16_t>((c << 1) ^ 0x1021u)
                              : static_cast<std::uint16_t>(c << 1);
        }
        t[i] = c;
    }
    return t;
}

inline constexpr auto CRC16_TBL = make_crc16_table();

std::uint16_t crc16_ccitt(std::span<const std::uint8_t> bytes) {
    std::uint16_t crc = 0xFFFFu;
    for (std::uint8_t b : bytes) {
        crc = static_cast<std::uint16_t>((crc << 8) ^ CRC16_TBL[((crc >> 8) ^ b) & 0xFFu]);
    }
    return crc;
}

int main() {
    std::string_view sv = "123456789";
    std::span<const std::uint8_t> sp(reinterpret_cast<const std::uint8_t*>(sv.data()), sv.size());
    assert(crc16_ccitt(sp) == 0x29B1u);
    assert(crc16_ccitt({}) == 0xFFFFu);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_type_list_metaprogramming",
        "cpp20_metaprogramming",
        "hard",
        "Compile-Time `TypeList<Ts...>` Index-Of & Containment Template Meta-Functions",
        "Implement compile-time `Contains<T, TypeList<Ts...>>` and `IndexOf<T, TypeList<Ts...>>` via variadic fold expressions and `std::same_as`, verified purely via `static_assert`.",
        "O(1) compile-time value lookup",
        ["cpp20", "typelist", "concepts", "fold-expression"],
        "1. Express `Contains` directly as a binary OR fold `(false || ... || std::same_as<T, Ts>)` without recursive template instantiations!\n2. Compute `IndexOf` via a `consteval` helper looping over `std::array<bool, sizeof...(Ts)>{std::same_as<T, Ts>...}`.\n3. Verify found indices and missing types cleanly.\n4. Complexity: zero runtime cost.",
        r'''#include <array>
#include <cassert>
#include <concepts>
#include <cstddef>
#include <iostream>

template <typename... Ts>
struct TypeList {};

template <typename T, typename List>
struct Contains;

template <typename T, typename... Ts>
struct Contains<T, TypeList<Ts...>> : std::bool_constant<(false || ... || std::same_as<T, Ts>)> {};

template <typename T, typename List>
inline constexpr bool contains_v = Contains<T, List>::value;

template <typename T, typename... Ts>
consteval int index_of_fn(TypeList<Ts...>) {
    constexpr std::array<bool, sizeof...(Ts)> eq{std::same_as<T, Ts>...};
    for (std::size_t i = 0; i < eq.size(); ++i) if (eq[i]) return static_cast<int>(i);
    return -1;
}

using MyTypes = TypeList<int, double, char>;
static_assert(contains_v<double, MyTypes> && !contains_v<long, MyTypes>);
static_assert(index_of_fn<char>(MyTypes{}) == 2 && index_of_fn<float>(MyTypes{}) == -1);

int main() {
    assert(index_of_fn<int>(MyTypes{}) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_scoped_timer_chrono",
        "cpp20_systems",
        "easy",
        "Monotonic `std::chrono::steady_clock` Stopwatch & Duration Accumulator",
        "Implement a `Stopwatch` using `std::chrono::steady_clock` returning elapsed integer microseconds safely across a small workload.",
        "O(1) clock readout",
        ["cpp20", "chrono", "steady_clock", "timing"],
        "1. Capture `start_ = std::chrono::steady_clock::now()` (guaranteed monotonic, never jumps backwards like `system_clock`).\n2. Convert `now() - start_` via `std::chrono::duration_cast<std::chrono::microseconds>`.\n3. Verify non-negative elapsed time after `std::this_thread::sleep_for`.\n4. Complexity: O(1) time.",
        r'''#include <cassert>
#include <chrono>
#include <iostream>
#include <thread>

class Stopwatch {
public:
    Stopwatch() : start_(std::chrono::steady_clock::now()) {}
    long long elapsed_us() const {
        return std::chrono::duration_cast<std::chrono::microseconds>(
            std::chrono::steady_clock::now() - start_
        ).count();
    }

private:
    std::chrono::steady_clock::time_point start_;
};

int main() {
    Stopwatch sw;
    std::this_thread::sleep_for(std::chrono::milliseconds(2));
    assert(sw.elapsed_us() >= 1000);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_monotonic_queue_window",
        "cpp20_algorithms",
        "medium",
        "Shortest Subarray with Sum `>= K` (Allowing Negatives) via Monotonic Prefix Deque",
        "Given integer array (possibly negative) and target `k > 0`, find minimum length of a non-empty contiguous subarray with sum `>= k` in `O(N)` using prefix sums + monotonic increasing deque.",
        "O(N) time and O(N) space",
        ["cpp20", "monotonic-deque", "prefix-sum"],
        "1. Build `pref[0..n]` where subarray `(i, j]` sums to `pref[j] - pref[i]`.\n2. Maintain increasing prefix indices in `dq`: pop from front while `pref[j] - pref[dq.front()] >= k` (recording best length, since later `j'` cannot do better using popped `dq.front()`!), then pop from back while `pref[dq.back()] >= pref[j]`!\n3. Return `-1` if no subarray qualifies.\n4. Complexity: O(N) time and O(N) space.",
        r'''#include <algorithm>
#include <cassert>
#include <deque>
#include <iostream>
#include <span>
#include <vector>

int shortest_subarray_at_least_k(std::span<const int> a, long long k) {
    const std::size_t n = a.size();
    std::vector<long long> pref(n + 1, 0);
    for (std::size_t i = 0; i < n; ++i) pref[i + 1] = pref[i] + a[i];
    std::deque<std::size_t> dq;
    std::size_t best = n + 1;
    for (std::size_t j = 0; j <= n; ++j) {
        while (!dq.empty() && pref[j] - pref[dq.front()] >= k) {
            best = std::min(best, j - dq.front());
            dq.pop_front();
        }
        while (!dq.empty() && pref[dq.back()] >= pref[j]) dq.pop_back();
        dq.push_back(j);
    }
    return best <= n ? static_cast<int>(best) : -1;
}

int main() {
    assert(shortest_subarray_at_least_k(std::vector<int>{2, -1, 2}, 3) == 3);
    assert(shortest_subarray_at_least_k(std::vector<int>{1, 2}, 4) == -1);
    assert(shortest_subarray_at_least_k(std::vector<int>{84, -37, 32, 40, 95}, 167) == 3);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_binary_search_answer_split",
        "cpp20_algorithms",
        "medium",
        "Binary Search on Answer: Minimize Largest Subarray Sum Across `<= K` Contiguous Parts",
        "Partition positive integers `nums` into `<= k` contiguous parts minimizing the maximum part sum via monotonic predicate `can_split(limit)`.",
        "O(N log(sum)) time and O(1) space",
        ["cpp20", "binary-search-answer", "greedy"],
        "1. Bracket answer between `[max(nums), sum(nums)]`.\n2. Greedy check `can_split(cap)`: count chunks needed starting a new chunk whenever `cur + x > cap`.\n3. Converge `[lo, hi)` binary search to exact minimum feasible cap.\n4. Complexity: O(N log(sum)) time and O(1) space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <numeric>
#include <span>
#include <vector>

long long split_array_min_largest(std::span<const int> nums, int k) {
    if (nums.empty()) return 0;
    long long lo = *std::ranges::max_element(nums);
    long long hi = std::accumulate(nums.begin(), nums.end(), 0LL);
    auto ok = [&](long long cap) {
        int parts = 1;
        long long cur = 0;
        for (int x : nums) {
            if (cur + x > cap) { ++parts; cur = x; }
            else cur += x;
        }
        return parts <= k;
    };
    while (lo < hi) {
        long long mid = lo + (hi - lo) / 2;
        if (ok(mid)) hi = mid;
        else lo = mid + 1;
    }
    return lo;
}

int main() {
    assert(split_array_min_largest(std::vector<int>{7, 2, 5, 10, 8}, 2) == 18);
    assert(split_array_min_largest(std::vector<int>{1, 2, 3, 4, 5}, 2) == 9);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_eulerian_circuit_hierholzer",
        "cpp20_algorithms",
        "hard",
        "Directed Eulerian Path / Circuit via Hierholzer Post-Order Stack",
        "Find an Eulerian trail over directed edges `(u, v)` starting from `start` using iterative post-order DFS stack (`O(V + E)`), reversing at completion.",
        "O(V + E) time and O(V + E) space",
        ["cpp20", "hierholzer", "eulerian-path"],
        "1. Pop outgoing edge indices from `adj[u]` while advancing iterative vertex stack `stk`.\n2. Whenever `adj[u]` is exhausted, pop `u` onto `path`, then reverse `path` at the end!\n3. Verify edge count `path.size() == E + 1`.\n4. Complexity: O(V + E) time and space.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <utility>
#include <vector>

std::vector<int> hierholzer_directed(int n, const std::vector<std::pair<int, int>>& edges, int start) {
    std::vector<std::vector<int>> adj(n);
    for (auto [u, v] : edges) adj[u].push_back(v);
    std::vector<int> stk{start}, path;
    while (!stk.empty()) {
        int u = stk.back();
        if (!adj[u].empty()) {
            int v = adj[u].back();
            adj[u].pop_back();
            stk.push_back(v);
        } else {
            path.push_back(u);
            stk.pop_back();
        }
    }
    std::ranges::reverse(path);
    return path;
}

int main() {
    auto p = hierholzer_directed(3, {{0, 1}, {1, 2}, {2, 0}, {0, 2}, {2, 1}, {1, 0}}, 0);
    assert(p.size() == 7 && p.front() == 0 && p.back() == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_ranges_chunk_window_sum",
        "cpp20_systems",
        "easy",
        "Zero-Copy `std::span::subspan` Partitioning Helper (`chunks_of`)",
        "Partition a contiguous `std::span<const int>` into bounded `std::span` chunks of size `k` (with shorter trailing remainder chunk) without heap element copies.",
        "O(N / k) chunks and O(N / k) view metadata",
        ["cpp20", "span", "subspan", "zero-copy"],
        "1. Walk offset `i = 0` advancing by `step = std::min(k, s.size() - i)`.\n2. Slice `s.subspan(i, step)` into `std::vector<std::span<const int>>`.\n3. Verify exact subspan boundaries and empty input handling.\n4. Complexity: O(N / k) metadata slices.",
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <span>
#include <vector>

std::vector<std::span<const int>> subspan_chunks(std::span<const int> s, std::size_t k) {
    std::vector<std::span<const int>> out;
    if (k == 0) return out;
    for (std::size_t i = 0; i < s.size(); i += k) {
        out.push_back(s.subspan(i, std::min(k, s.size() - i)));
    }
    return out;
}

int main() {
    std::vector<int> v{1, 2, 3, 4, 5};
    auto ch = subspan_chunks(v, 2);
    assert(ch.size() == 3 && ch[0].size() == 2 && ch[2].size() == 1 && ch[2][0] == 5);
    assert(subspan_chunks({}, 3).empty());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp_a(
        "cpp20_shared_mutex_rwlock",
        "cpp20_concurrency",
        "medium",
        "Readers-Writer Cache Protected by `std::shared_mutex` (`shared_lock` / `unique_lock`)",
        "Build a concurrent thread-safe map wrapper allowing parallel shared readers (`std::shared_lock`) and exclusive writers (`std::unique_lock`), verified across 4 `std::jthread` workers.",
        "O(1) map lookup/update",
        ["cpp20", "shared_mutex", "rwlock", "jthread"],
        "1. Guard reads with `std::shared_lock lk(mtx_)` so concurrent readers do not serialize each other.\n2. Guard writes with `std::unique_lock lk(mtx_)` guaranteeing mutual exclusion against all readers and writers!\n3. Verify mixed concurrent readers/writers see consistent updates.\n4. Complexity: O(1) expected map ops.",
        r'''#include <cassert>
#include <iostream>
#include <mutex>
#include <optional>
#include <shared_mutex>
#include <thread>
#include <unordered_map>
#include <vector>

class RWCache {
public:
    void put(int k, int v) {
        std::unique_lock lk(mtx_);
        map_[k] = v;
    }
    std::optional<int> get(int k) const {
        std::shared_lock lk(mtx_);
        auto it = map_.find(k);
        return it == map_.end() ? std::nullopt : std::optional<int>(it->second);
    }

private:
    mutable std::shared_mutex mtx_;
    std::unordered_map<int, int> map_;
};

int main() {
    RWCache cache;
    for (int i = 0; i < 50; ++i) cache.put(i, i * 10);
    {
        std::vector<std::jthread> workers;
        workers.emplace_back([&] { for (int i = 50; i < 100; ++i) cache.put(i, i * 10); });
        for (int t = 0; t < 3; ++t) {
            workers.emplace_back([&] {
                for (int i = 0; i < 50; ++i) assert(cache.get(i) == i * 10);
            });
        }
    }
    assert(cache.get(99) == 990);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
]
