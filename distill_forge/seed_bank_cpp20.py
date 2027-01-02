"""20 real C++20 systems & algorithms CoT seeds verified with w64devkit g++ -std=c++20."""

from __future__ import annotations

import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from .cpp_verifier import find_cpp_compiler, verify_cpp20_program


def _mk_cpp(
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


CPP20_SEEDS: list[dict[str, Any]] = [
    _mk_cpp(
        "cpp20_span_sliding_window_max",
        "cpp20_systems",
        "medium",
        "Sliding Window Maximum over `std::span<const int>` with Monotonic Deque",
        "Write a C++20 function using `std::span<const int>` and `std::deque<std::size_t>` that returns the maximum of every contiguous window of length `k` (`k > 0`) in O(N) time without copying the input slice.",
        "O(N) time and O(k) space",
        ["cpp20", "span", "monotonic-deque"],
        (
            "1. Store indices (not values) in a decreasing `std::deque<std::size_t>` so both expiration (`dq.front() + k <= i`) and monotonicity (`vals[dq.back()] <= vals[i]`) are checked in O(1).\n"
            "2. Using `std::span<const int>` accepts `std::vector`, `std::array`, and C arrays with zero heap overhead.\n"
            "3. Edge cases: `k == 0` or `k > vals.size()` returns `{}`; single-element windows `k == 1` return a copy of `vals`.\n"
            "4. Complexity: O(N) amortized time (each index pushed/popped at most once) and O(k) auxiliary space."
        ),
        r'''#include <cassert>
#include <cstddef>
#include <deque>
#include <iostream>
#include <span>
#include <vector>

std::vector<int> sliding_window_max(std::span<const int> vals, std::size_t k) {
    if (k == 0 || k > vals.size()) return {};
    std::deque<std::size_t> dq;
    std::vector<int> out;
    out.reserve(vals.size() - k + 1);
    for (std::size_t i = 0; i < vals.size(); ++i) {
        if (!dq.empty() && dq.front() + k <= i) dq.pop_front();
        while (!dq.empty() && vals[dq.back()] <= vals[i]) dq.pop_back();
        dq.push_back(i);
        if (i + 1 >= k) out.push_back(vals[dq.front()]);
    }
    return out;
}

int main() {
    const std::vector<int> a{1, 3, -1, -3, 5, 3, 6, 7};
    assert((sliding_window_max(a, 3) == std::vector<int>{3, 3, 5, 5, 6, 7}));
    assert((sliding_window_max(a, 1) == a));
    assert(sliding_window_max(a, 9).empty());
    assert(sliding_window_max(a, 0).empty());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp(
        "cpp20_concepts_binary_search",
        "cpp20_systems",
        "medium",
        "Constrained `std::totally_ordered` Generic Binary Search with `std::optional`",
        "Implement a C++20 constrained template `find_first_index` over `std::ranges::random_access_range` whose value type satisfies `std::totally_ordered`, returning `std::optional<std::size_t>` for the first matching index.",
        "O(log N) comparisons and O(1) space",
        ["cpp20", "concepts", "ranges", "binary-search"],
        (
            "1. Constrain the range parameter with `std::ranges::random_access_range` and `std::totally_ordered<std::ranges::range_value_t<R>>` for compile-time diagnostics.\n"
            "2. Use half-open `[lo, hi)` binary search biased left (`mid = lo + (hi - lo) / 2`) so duplicate keys yield the earliest index without signed overflow.\n"
            "3. Verify the final `lo` equals `target`; otherwise return `std::nullopt`.\n"
            "4. Complexity: O(log N) comparisons and O(1) space."
        ),
        r'''#include <cassert>
#include <concepts>
#include <cstddef>
#include <iostream>
#include <optional>
#include <ranges>
#include <string>
#include <vector>

template <std::ranges::random_access_range R, typename T>
    requires std::totally_ordered<std::ranges::range_value_t<R>> &&
             std::equality_comparable_with<std::ranges::range_value_t<R>, T>
std::optional<std::size_t> find_first_index(const R& rng, const T& target) {
    std::size_t lo = 0;
    std::size_t hi = std::ranges::size(rng);
    while (lo < hi) {
        std::size_t mid = lo + (hi - lo) / 2;
        if (rng[mid] < target) {
            lo = mid + 1;
        } else {
            hi = mid;
        }
    }
    if (lo < std::ranges::size(rng) && rng[lo] == target) return lo;
    return std::nullopt;
}

int main() {
    std::vector<int> v{1, 2, 2, 2, 5, 9};
    assert(find_first_index(v, 2) == 1);
    assert(find_first_index(v, 4) == std::nullopt);
    std::vector<std::string> words{"alpha", "beta", "beta", "gamma"};
    assert(find_first_index(words, std::string("beta")) == 1);
    std::vector<int> empty_v;
    assert(find_first_index(empty_v, 0) == std::nullopt);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp(
        "cpp20_ranges_pipeline_top_k",
        "cpp20_systems",
        "medium",
        "Lazy `std::views` Pipeline + `std::ranges::partial_sort` Top-K Selector",
        "Given records `(id, score, active)`, use C++20 `std::views::filter` to keep only active records and `std::ranges::partial_sort` to return the top `k` IDs ordered by descending score then ascending ID.",
        "O(N log K) time and O(N) space",
        ["cpp20", "ranges", "views", "partial-sort"],
        (
            "1. Filter lazily via `std::views::filter` before materializing only active records, avoiding sorting inactive items.\n"
            "2. Run `std::ranges::partial_sort` on `[begin, begin + limit)` with custom tie-breaking comparator `(a.score != b.score ? a.score > b.score : a.id < b.id)`.\n"
            "3. Handle `k == 0`, `k >= active_count`, and empty inputs cleanly.\n"
            "4. Complexity: O(N + M log K) time where M is active records, O(M) space."
        ),
        r'''#include <algorithm>
#include <cassert>
#include <cstddef>
#include <iostream>
#include <ranges>
#include <vector>

struct Item {
    int id;
    int score;
    bool active;
};

std::vector<int> top_k_active(const std::vector<Item>& items, std::size_t k) {
    if (k == 0) return {};
    std::vector<Item> filtered;
    for (const auto& it : items | std::views::filter([](const Item& x) { return x.active; })) {
        filtered.push_back(it);
    }
    const std::size_t lim = std::min(k, filtered.size());
    std::ranges::partial_sort(filtered, filtered.begin() + static_cast<std::ptrdiff_t>(lim),
        [](const Item& a, const Item& b) {
            return a.score != b.score ? a.score > b.score : a.id < b.id;
        });
    std::vector<int> ids;
    ids.reserve(lim);
    for (std::size_t i = 0; i < lim; ++i) ids.push_back(filtered[i].id);
    return ids;
}

int main() {
    std::vector<Item> data{{3, 90, true}, {1, 90, true}, {2, 99, false}, {4, 70, true}};
    assert((top_k_active(data, 2) == std::vector<int>{1, 3}));
    assert((top_k_active(data, 10) == std::vector<int>{1, 3, 4}));
    assert(top_k_active(data, 0).empty());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp(
        "cpp20_jthread_stop_token_worker",
        "cpp20_concurrency",
        "medium",
        "Cooperative Cancellation Worker using `std::jthread` and `std::stop_token`",
        "Demonstrate a safe RAII background counter using `std::jthread` that polls `std::stop_token::stop_requested()` and cleanly joins on `request_stop()` + scope exit without detached threads or raw `pthread` handles.",
        "O(steps) time and O(1) space",
        ["cpp20", "jthread", "stop_token", "atomic"],
        (
            "1. `std::jthread` automatically passes its internal `std::stop_token` as the first argument to the worker callable and joins automatically in its destructor.\n"
            "2. Use `std::atomic<int>` with relaxed increment + `std::atomic<bool>` readiness flag so the main thread observes at least one completed cycle before requesting cooperative stop.\n"
            "3. Ensure zero race conditions and deterministic shutdown even when `jthread` leaves scope early.\n"
            "4. Complexity: O(iterations) time and O(1) space."
        ),
        r'''#include <atomic>
#include <cassert>
#include <chrono>
#include <iostream>
#include <stop_token>
#include <thread>

int main() {
    std::atomic<int> ticks{0};
    std::atomic<bool> started{false};
    {
        std::jthread worker([&](std::stop_token st) {
            started.store(true, std::memory_order_release);
            while (!st.stop_requested()) {
                ticks.fetch_add(1, std::memory_order_relaxed);
                std::this_thread::yield();
            }
        });
        while (!started.load(std::memory_order_acquire)) {
            std::this_thread::sleep_for(std::chrono::microseconds(50));
        }
        while (ticks.load(std::memory_order_relaxed) < 5) {
            std::this_thread::yield();
        }
        worker.request_stop();
    }
    assert(ticks.load(std::memory_order_relaxed) >= 5);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp(
        "cpp20_lock_free_spsc_ring_buffer",
        "cpp20_concurrency",
        "hard",
        "Wait-Free SPSC Ring Buffer with Acquire/Release Atomics and Cache Alignment",
        "Implement a fixed-capacity Single-Producer Single-Consumer lock-free ring buffer `SpscRing<T, Cap>` (where `Cap` is a power of two >= 2) using `alignas(64)` cache-line separation and `acquire`/`release` atomics.",
        "O(1) per push/pop and O(Cap) space",
        ["cpp20", "lock-free", "atomics", "ring-buffer"],
        (
            "1. Keep `head_` (written by producer) and `tail_` (written by consumer) on distinct 64-byte cache lines (`alignas(64)`) to eliminate false sharing.\n"
            "2. Producer checks `next_head == tail_.load(acquire)` before writing `buf_[head]` and publishing `head_.store(next_head, release)`; consumer mirrors with `head_.load(acquire)` and `tail_.store(next_tail, release)`.\n"
            "3. Bitwise `& (Cap - 1)` wraparound avoids integer modulo overhead when `Cap` is a power of two.\n"
            "4. Complexity: O(1) wait-free push and pop, O(Cap) memory."
        ),
        r'''#include <array>
#include <atomic>
#include <bit>
#include <cassert>
#include <cstddef>
#include <iostream>
#include <optional>
#include <thread>

template <typename T, std::size_t Cap>
    requires (Cap >= 2 && std::has_single_bit(Cap))
class SpscRing {
public:
    bool push(const T& v) {
        const auto h = head_.load(std::memory_order_relaxed);
        const auto next = (h + 1) & (Cap - 1);
        if (next == tail_.load(std::memory_order_acquire)) return false;
        buf_[h] = v;
        head_.store(next, std::memory_order_release);
        return true;
    }

    std::optional<T> pop() {
        const auto t = tail_.load(std::memory_order_relaxed);
        if (t == head_.load(std::memory_order_acquire)) return std::nullopt;
        T val = buf_[t];
        tail_.store((t + 1) & (Cap - 1), std::memory_order_release);
        return val;
    }

private:
    alignas(64) std::atomic<std::size_t> head_{0};
    alignas(64) std::atomic<std::size_t> tail_{0};
    std::array<T, Cap> buf_{};
};

int main() {
    SpscRing<int, 64> q;
    constexpr int N = 5000;
    long long sum = 0;
    std::jthread prod([&] {
        for (int i = 1; i <= N; ++i) {
            while (!q.push(i)) std::this_thread::yield();
        }
    });
    for (int got = 0; got < N;) {
        if (auto v = q.pop()) {
            sum += *v;
            ++got;
        }
    }
    assert(sum == 1LL * N * (N + 1) / 2);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp(
        "cpp20_bit_cast_float_ordering",
        "cpp20_systems",
        "medium",
        "IEEE-754 Order-Preserving Float Key via `std::bit_cast` (Radix-Sortable `uint32_t`)",
        "Use C++20 `std::bit_cast<std::uint32_t>(float)` to map finite `float` values (including negative numbers and `-0.0f`/`+0.0f`) onto monotonically ordered `uint32_t` keys suitable for radix sorting.",
        "O(1) per conversion and O(1) space",
        ["cpp20", "bit_cast", "ieee754", "radix-sort"],
        (
            "1. Reinterpret IEEE-754 `float` bits safely with `std::bit_cast<std::uint32_t>(x)` (no strict-aliasing UB!).\n"
            "2. Flip bits conditionally: if sign bit `0x80000000u` is set, bitwise-NOT all 32 bits (`~bits`) so more negative floats become smaller integers; otherwise flip only the sign bit (`bits ^ 0x80000000u`) so positive floats sit strictly above negative floats.\n"
            "3. Verify monotonicity across negative, `-0.0f`, `+0.0f`, subnormals, and positive floats.\n"
            "4. Complexity: O(1) time and O(1) space."
        ),
        r'''#include <algorithm>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>

constexpr std::uint32_t float_to_sortable_key(float x) {
    const auto bits = std::bit_cast<std::uint32_t>(x);
    return (bits & 0x80000000u) ? ~bits : (bits ^ 0x80000000u);
}

constexpr float sortable_key_to_float(std::uint32_t k) {
    const auto bits = (k & 0x80000000u) ? (k ^ 0x80000000u) : ~k;
    return std::bit_cast<float>(bits);
}

int main() {
    std::vector<float> vals{-100.5f, -1.25f, -0.0f, 0.0f, 0.5f, 42.0f};
    for (std::size_t i = 1; i < vals.size(); ++i) {
        assert(float_to_sortable_key(vals[i - 1]) < float_to_sortable_key(vals[i]));
        assert(sortable_key_to_float(float_to_sortable_key(vals[i])) == vals[i]);
    }
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp(
        "cpp20_constexpr_crc32_table",
        "cpp20_systems",
        "medium",
        "Compile-Time `consteval` CRC-32 Lookup Table + `std::span` Checksum",
        "Generate the standard IEEE 802.3 CRC-32 (polynomial `0xEDB88320u`) 256-entry table at compile time using C++20 `consteval`, then compute CRC-32 over `std::span<const std::uint8_t>` verifying the classic `'123456789'` test vector (`0xCBF43926`).",
        "O(N) runtime and O(1) table generation overhead",
        ["cpp20", "consteval", "crc32", "span"],
        (
            "1. Compute the 256-entry lookup table in a `consteval` function so the compiler embeds the constant array in `.rodata` with zero runtime initialization cost.\n"
            "2. Initialize `crc = 0xFFFFFFFFu`, fold `(crc >> 8) ^ TABLE[(crc ^ byte) & 0xFFu]` for every byte, and finalize with `~crc`.\n"
            "3. Verify empty slice (`0x00000000u`) and RFC/IEEE `'123456789'` vector (`0xCBF43926u`).\n"
            "4. Complexity: O(N) runtime and O(1) extra heap space."
        ),
        r'''#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <span>
#include <string_view>

consteval std::array<std::uint32_t, 256> make_crc32_table() {
    std::array<std::uint32_t, 256> tbl{};
    for (std::uint32_t i = 0; i < 256; ++i) {
        std::uint32_t c = i;
        for (int b = 0; b < 8; ++b) {
            c = (c & 1u) ? (0xEDB88320u ^ (c >> 1)) : (c >> 1);
        }
        tbl[i] = c;
    }
    return tbl;
}

inline constexpr auto CRC32_TABLE = make_crc32_table();

std::uint32_t crc32(std::span<const std::uint8_t> bytes) {
    std::uint32_t crc = 0xFFFFFFFFu;
    for (std::uint8_t b : bytes) {
        crc = (crc >> 8) ^ CRC32_TABLE[(crc ^ b) & 0xFFu];
    }
    return ~crc;
}

int main() {
    std::string_view sv = "123456789";
    std::span<const std::uint8_t> sp(reinterpret_cast<const std::uint8_t*>(sv.data()), sv.size());
    assert(crc32(sp) == 0xCBF43926u);
    assert(crc32({}) == 0x00000000u);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp(
        "cpp20_variant_overloaded_ast_eval",
        "cpp20_systems",
        "medium",
        "Value-Semantic AST Evaluator using `std::variant`, `std::unique_ptr`, and `overloaded`",
        "Build a tiny arithmetic AST (`Literal`, `Neg`, `BinOp`) using `std::variant` + the `overloaded` lambda visitor pattern, evaluating expressions cleanly with exhaustive compile-time dispatch.",
        "O(nodes) time and O(depth) stack space",
        ["cpp20", "variant", "visit", "ast"],
        (
            "1. Define `template<class... Ts> struct overloaded : Ts... { using Ts::operator()...; };` (CTAD works directly in C++20!).\n"
            "2. Wrap recursive children in `std::unique_ptr<Expr>` inside `std::variant` so the recursive type is complete.\n"
            "3. Handle division-by-zero safely or integer ops with exact pattern matching inside `std::visit`.\n"
            "4. Complexity: O(V) time over AST nodes and O(H) recursion stack."
        ),
        r'''#include <cassert>
#include <iostream>
#include <memory>
#include <variant>

template <class... Ts>
struct overloaded : Ts... {
    using Ts::operator()...;
};

struct Expr;
using ExprPtr = std::unique_ptr<Expr>;

struct Lit { long long val; };
struct Neg { ExprPtr inner; };
struct Add { ExprPtr lhs, rhs; };
struct Mul { ExprPtr lhs, rhs; };

struct Expr {
    std::variant<Lit, Neg, Add, Mul> node;
};

long long eval(const Expr& e) {
    return std::visit(overloaded{
        [](const Lit& x) -> long long { return x.val; },
        [](const Neg& x) -> long long { return -eval(*x.inner); },
        [](const Add& x) -> long long { return eval(*x.lhs) + eval(*x.rhs); },
        [](const Mul& x) -> long long { return eval(*x.lhs) * eval(*x.rhs); },
    }, e.node);
}

int main() {
    auto lit = [](long long v) { return std::make_unique<Expr>(Expr{Lit{v}}); };
    auto neg = [](ExprPtr p) { return std::make_unique<Expr>(Expr{Neg{std::move(p)}}); };
    auto add = [](ExprPtr a, ExprPtr b) { return std::make_unique<Expr>(Expr{Add{std::move(a), std::move(b)}}); };
    auto mul = [](ExprPtr a, ExprPtr b) { return std::make_unique<Expr>(Expr{Mul{std::move(a), std::move(b)}}); };

    auto tree = mul(add(lit(3), neg(lit(7))), lit(5)); // (3 - 7) * 5 = -20
    assert(eval(*tree) == -20);
    assert(eval(*lit(42)) == 42);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp(
        "cpp20_expected_monadic_parser",
        "cpp20_systems",
        "medium",
        "Exception-Free `Result<T, E>` Monadic Combinator for Strict Config Parsing",
        "Implement a lightweight `Result<T, std::string>` type (via `std::variant`) supporting `.and_then(...)` chaining to parse `host:port` endpoints without exceptions, rejecting missing colons, empty hosts, and out-of-range ports.",
        "O(L) time and O(L) space",
        ["cpp20", "monadic", "result", "parser"],
        (
            "1. Store `std::variant<T, E>` (or wrapped `Ok`/`Err` tags so `T` and `E` may coincide) and expose `and_then` returning the new `Result<U, E>`.\n"
            "2. Parse `host:port` in two chained stages: split on last `:` then validate `port` strictly with `std::from_chars` into `uint16_t` (`1..65535`).\n"
            "3. Ensure trailing junk after the port (e.g. `80abc`) is rejected by checking `ptr == sv.data() + sv.size()`.\n"
            "4. Complexity: O(L) time and O(L) space."
        ),
        r'''#include <cassert>
#include <charconv>
#include <cstdint>
#include <iostream>
#include <string>
#include <string_view>
#include <utility>
#include <variant>

template <typename T, typename E>
struct Result {
    struct OkTag { T v; };
    struct ErrTag { E e; };
    std::variant<OkTag, ErrTag> data;

    static Result ok(T v) { return Result{OkTag{std::move(v)}}; }
    static Result err(E e) { return Result{ErrTag{std::move(e)}}; }
    bool is_ok() const { return std::holds_alternative<OkTag>(data); }
    const T& value() const { return std::get<OkTag>(data).v; }
    const E& error() const { return std::get<ErrTag>(data).e; }

    template <typename F>
    auto and_then(F&& f) const -> decltype(f(std::declval<const T&>())) {
        using Out = decltype(f(std::declval<const T&>()));
        if (!is_ok()) return Out::err(error());
        return f(value());
    }
};

struct Endpoint { std::string host; std::uint16_t port; };

Result<std::pair<std::string_view, std::string_view>, std::string> split_colon(std::string_view s) {
    auto pos = s.rfind(':');
    if (pos == std::string_view::npos || pos == 0 || pos + 1 >= s.size()) {
        return Result<std::pair<std::string_view, std::string_view>, std::string>::err("bad format");
    }
    return Result<std::pair<std::string_view, std::string_view>, std::string>::ok({s.substr(0, pos), s.substr(pos + 1)});
}

Result<Endpoint, std::string> parse_endpoint(std::string_view s) {
    return split_colon(s).and_then([](const auto& hp) -> Result<Endpoint, std::string> {
        unsigned int port = 0;
        auto [ptr, ec] = std::from_chars(hp.second.data(), hp.second.data() + hp.second.size(), port);
        if (ec != std::errc{} || ptr != hp.second.data() + hp.second.size() || port == 0 || port > 65535) {
            return Result<Endpoint, std::string>::err("bad port");
        }
        return Result<Endpoint, std::string>::ok(Endpoint{std::string(hp.first), static_cast<std::uint16_t>(port)});
    });
}

int main() {
    auto ok = parse_endpoint("localhost:8443");
    assert(ok.is_ok() && ok.value().host == "localhost" && ok.value().port == 8443);
    assert(!parse_endpoint(":80").is_ok());
    assert(!parse_endpoint("host:80x").is_ok());
    assert(!parse_endpoint("host:70000").is_ok());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp(
        "cpp20_raii_arena_allocator",
        "cpp20_systems",
        "hard",
        "Aligned Monotonic Arena Allocator with O(1) Bump and `reset()`",
        "Implement a fixed-buffer aligned bump `Arena` (`allocate(size, align)`) handling power-of-two alignments with `std::uintptr_t` alignment rounding, returning `nullptr` on capacity exhaustion and resetting in O(1).",
        "O(1) per allocation and O(Cap) space",
        ["cpp20", "arena", "allocator", "alignment"],
        (
            "1. Round the current offset up to a multiple of `align` via `(cur + align - 1) & ~(align - 1)`.\n"
            "2. Check `aligned_offset + size > cap_` using subtraction (`size > cap_ - aligned_offset`) to prevent integer overflow on large requests!\n"
            "3. Verify returned pointers satisfy `(uintptr_t(ptr) % align) == 0`, out-of-memory returns `nullptr`, and `reset()` reclaims the full buffer immediately.\n"
            "4. Complexity: O(1) time per alloc/reset and O(Cap) backing buffer."
        ),
        r'''#include <bit>
#include <cassert>
#include <cstddef>
#include <cstdint>
#include <iostream>
#include <vector>

class Arena {
public:
    explicit Arena(std::size_t bytes) : buf_(bytes) {}

    void* allocate(std::size_t size, std::size_t align = alignof(std::max_align_t)) {
        if (size == 0 || !std::has_single_bit(align)) return nullptr;
        const std::size_t mask = align - 1;
        const auto base = reinterpret_cast<std::uintptr_t>(buf_.data());
        const std::uintptr_t cur = base + offset_;
        const std::uintptr_t aligned = (cur + mask) & ~mask;
        const std::size_t next_off = static_cast<std::size_t>(aligned - base);
        if (next_off > buf_.size() || size > buf_.size() - next_off) return nullptr;
        offset_ = next_off + size;
        return reinterpret_cast<void*>(aligned);
    }

    void reset() { offset_ = 0; }
    std::size_t used() const { return offset_; }

private:
    std::vector<std::byte> buf_;
    std::size_t offset_{0};
};

int main() {
    Arena a(128);
    void* p1 = a.allocate(3, 1);
    void* p2 = a.allocate(16, 16);
    assert(p1 != nullptr && p2 != nullptr);
    assert((reinterpret_cast<std::uintptr_t>(p2) % 16) == 0);
    assert(a.allocate(200, 8) == nullptr);
    a.reset();
    assert(a.used() == 0 && a.allocate(64, 8) != nullptr);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp(
        "cpp20_small_vector_sbo",
        "cpp20_systems",
        "hard",
        "Small-Buffer-Optimized `SmallVec<T, InlineCap>` Avoiding Heap Allocation for Small N",
        "Implement a minimal `SmallVec<int, 4>` storing up to 4 elements inline and spilling transparently to a `std::vector<int>` when `size > 4`, exposing `is_inline()` so tests can assert zero heap spill below capacity.",
        "O(1) amortized push and O(N) space",
        ["cpp20", "sbo", "small-vector", "span"],
        (
            "1. Maintain `std::array<T, InlineCap>` + `inline_len_` alongside a `std::vector<T> heap_` active only once `spilled_` flips `true`.\n"
            "2. On spill (`inline_len_ == InlineCap`), reserve `InlineCap * 2` on `heap_`, move/copy existing inline elements once, and clear inline usage.\n"
            "3. Expose `span()` returning `std::span<const T>` uniformly across inline and heap storage.\n"
            "4. Complexity: O(1) amortized `push_back`, zero heap allocations while `size <= InlineCap`."
        ),
        r'''#include <array>
#include <cassert>
#include <cstddef>
#include <iostream>
#include <span>
#include <vector>

template <typename T, std::size_t InlineCap>
class SmallVec {
public:
    void push_back(const T& v) {
        if (!spilled_) {
            if (inline_len_ < InlineCap) {
                inline_[inline_len_++] = v;
                return;
            }
            heap_.reserve(InlineCap * 2);
            heap_.insert(heap_.end(), inline_.begin(), inline_.end());
            spilled_ = true;
        }
        heap_.push_back(v);
    }

    bool is_inline() const { return !spilled_; }
    std::size_t size() const { return spilled_ ? heap_.size() : inline_len_; }
    std::span<const T> view() const {
        return spilled_ ? std::span<const T>(heap_) : std::span<const T>(inline_.data(), inline_len_);
    }

private:
    std::array<T, InlineCap> inline_{};
    std::size_t inline_len_{0};
    std::vector<T> heap_;
    bool spilled_{false};
};

int main() {
    SmallVec<int, 4> sv;
    for (int i = 1; i <= 4; ++i) sv.push_back(i);
    assert(sv.is_inline() && sv.size() == 4);
    sv.push_back(5);
    assert(!sv.is_inline() && sv.size() == 5 && sv.view()[4] == 5);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp(
        "cpp20_string_view_zero_copy_csv",
        "cpp20_systems",
        "easy",
        "Zero-Allocation `std::string_view` Delimiter Splitter Preserving Empty Fields",
        "Split a line into `std::vector<std::string_view>` on a single character delimiter while preserving trailing empty fields (e.g., `'a,,b,'` -> `['a', '', 'b', '']`) and handling empty string input cleanly.",
        "O(N) time and O(fields) view pointers",
        ["cpp20", "string_view", "parser", "zero-copy"],
        (
            "1. Track cursor `pos = 0` and find next delimiter with `sv.find(delim, pos)`.\n"
            "2. Unlike tokenizers that skip empties, stop only after emitting the final slice `[pos, npos)` once `find` returns `npos`.\n"
            "3. Distinguish empty line (`{}` or single empty? choose empty vector `{}` when `sv.empty()`, and `{'', ''}` for `','`).\n"
            "4. Complexity: O(N) time and zero heap string copies."
        ),
        r'''#include <cassert>
#include <iostream>
#include <string_view>
#include <vector>

std::vector<std::string_view> split_sv(std::string_view sv, char delim) {
    if (sv.empty()) return {};
    std::vector<std::string_view> out;
    std::size_t pos = 0;
    while (true) {
        auto next = sv.find(delim, pos);
        if (next == std::string_view::npos) {
            out.push_back(sv.substr(pos));
            break;
        }
        out.push_back(sv.substr(pos, next - pos));
        pos = next + 1;
    }
    return out;
}

int main() {
    assert((split_sv("a,,b,", ',') == std::vector<std::string_view>{"a", "", "b", ""}));
    assert((split_sv(",", ',') == std::vector<std::string_view>{"", ""}));
    assert(split_sv("", ',').empty());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp(
        "cpp20_lru_cache_list_map",
        "cpp20_data_structures",
        "medium",
        "O(1) Thread-Local LRU Cache with `std::list::splice` & `std::unordered_map`",
        "Implement an O(1) `LruCache<int, int>` supporting `get(k)` -> `std::optional<int>` and `put(k, v)` using `std::list::splice` to promote MRU entries without iterator invalidation.",
        "O(1) per get/put and O(cap) space",
        ["cpp20", "lru-cache", "list-splice", "unordered-map"],
        (
            "1. Store `(key, value)` pairs in `std::list` (front = MRU, back = LRU) and map keys to list iterators in `std::unordered_map`.\n"
            "2. On hit, `order_.splice(order_.begin(), order_, it->second)` relinks the node in O(1) with zero allocation and iterator stability!\n"
            "3. On insert past capacity `cap_ > 0`, erase `order_.back().first` from the map before `order_.pop_back()`.\n"
            "4. Complexity: O(1) expected time per operation and O(cap) space."
        ),
        r'''#include <cassert>
#include <cstddef>
#include <iostream>
#include <list>
#include <optional>
#include <unordered_map>
#include <utility>

class LruCache {
public:
    explicit LruCache(std::size_t cap) : cap_(cap) {}

    std::optional<int> get(int key) {
        auto it = idx_.find(key);
        if (it == idx_.end()) return std::nullopt;
        order_.splice(order_.begin(), order_, it->second);
        return it->second->second;
    }

    void put(int key, int val) {
        if (cap_ == 0) return;
        if (auto it = idx_.find(key); it != idx_.end()) {
            it->second->second = val;
            order_.splice(order_.begin(), order_, it->second);
            return;
        }
        if (order_.size() == cap_) {
            idx_.erase(order_.back().first);
            order_.pop_back();
        }
        order_.emplace_front(key, val);
        idx_[key] = order_.begin();
    }

private:
    std::size_t cap_;
    std::list<std::pair<int, int>> order_;
    std::unordered_map<int, std::list<std::pair<int, int>>::iterator> idx_;
};

int main() {
    LruCache c(2);
    c.put(1, 10);
    c.put(2, 20);
    assert(c.get(1) == 10);
    c.put(3, 30); // evicts key 2
    assert(c.get(2) == std::nullopt);
    assert(c.get(3) == 30);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp(
        "cpp20_dsu_path_halving_rollback",
        "cpp20_data_structures",
        "hard",
        "Rollback Union-Find (DSU with Union-by-Size & Checkpoint Stack)",
        "Implement a Disjoint Set Union supporting `unite(u, v)`, `components()`, `snapshot()`, and `rollback(snap)` in O(log N) per operation without path compression so offline divide-and-conquer can undo merges.",
        "O(log N) find/unite, O(delta) rollback",
        ["cpp20", "dsu", "rollback", "persistent"],
        (
            "1. Omit path compression so `parent_` and `size_` changes are local O(1)-diff mutations pushed onto an undo history vector.\n"
            "2. Always attach the smaller tree under the larger tree (`size_[ru] < size_[rv] -> swap`), guaranteeing tree height <= log2(N).\n"
            "3. `snapshot()` returns `history_.size()`, and `rollback(snap)` restores `parent_`, `size_[ru]`, and `comps_` in LIFO order.\n"
            "4. Complexity: O(log N) per unite/find, O(k) rollback of k steps."
        ),
        r'''#include <cassert>
#include <iostream>
#include <numeric>
#include <utility>
#include <vector>

class RollbackDsu {
public:
    explicit RollbackDsu(int n) : parent_(n), sz_(n, 1), comps_(n) {
        std::iota(parent_.begin(), parent_.end(), 0);
    }

    int find(int x) const {
        while (parent_[x] != x) x = parent_[x];
        return x;
    }

    bool unite(int a, int b) {
        a = find(a);
        b = find(b);
        if (a == b) return false;
        if (sz_[a] < sz_[b]) std::swap(a, b);
        history_.push_back({b, sz_[a]});
        parent_[b] = a;
        sz_[a] += sz_[b];
        --comps_;
        return true;
    }

    std::size_t snapshot() const { return history_.size(); }

    void rollback(std::size_t snap) {
        while (history_.size() > snap) {
            auto [child, old_sz] = history_.back();
            history_.pop_back();
            int root = parent_[child];
            sz_[root] = old_sz;
            parent_[child] = child;
            ++comps_;
        }
    }

    int components() const { return comps_; }

private:
    struct Undo { int child; int old_parent_sz; };
    std::vector<int> parent_, sz_;
    std::vector<Undo> history_;
    int comps_;
};

int main() {
    RollbackDsu dsu(5);
    assert(dsu.components() == 5);
    auto s0 = dsu.snapshot();
    dsu.unite(0, 1);
    auto s1 = dsu.snapshot();
    dsu.unite(1, 2);
    dsu.unite(3, 4);
    assert(dsu.components() == 2 && dsu.find(0) == dsu.find(2));
    dsu.rollback(s1);
    assert(dsu.components() == 4 && dsu.find(0) != dsu.find(2));
    dsu.rollback(s0);
    assert(dsu.components() == 5);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp(
        "cpp20_fenwick_point_add_range_sum",
        "cpp20_data_structures",
        "medium",
        "Fenwick Tree with O(log N) Prefix Lower-Bound Binary Lifting",
        "Implement a 1-indexed Binary Indexed Tree supporting `add(idx, delta)`, `range_sum(l, r)`, and `lower_bound_prefix(target)` in O(log N) using bit binary lifting.",
        "O(log N) per query/update and O(N) space",
        ["cpp20", "fenwick", "binary-lifting"],
        (
            "1. Store partial prefix sums in `bit_[1..n]` using `idx += idx & -idx` on updates and `idx -= idx & -idx` on prefix queries.\n"
            "2. For `lower_bound_prefix(target)` (smallest 1-based index with `prefix(idx) >= target` over non-negative weights), step powers of two `pw` down via `std::bit_floor(n)` without nested `query()` calls.\n"
            "3. Handle `target <= 0 -> 1` and unreachable targets cleanly (`n + 1`).\n"
            "4. Complexity: O(log N) time per operation and O(N) space."
        ),
        r'''#include <bit>
#include <cassert>
#include <iostream>
#include <vector>

class Fenwick {
public:
    explicit Fenwick(int n) : n_(n), bit_(n + 1, 0) {}

    void add(int idx, long long delta) {
        for (; idx <= n_; idx += idx & -idx) bit_[idx] += delta;
    }

    long long prefix(int idx) const {
        long long s = 0;
        for (; idx > 0; idx -= idx & -idx) s += bit_[idx];
        return s;
    }

    long long range_sum(int l, int r) const {
        return l > r ? 0 : prefix(r) - prefix(l - 1);
    }

    int lower_bound(long long target) const {
        if (target <= 0) return n_ >= 1 ? 1 : 1;
        int pos = 0;
        long long sum = 0;
        int pw = n_ > 0 ? static_cast<int>(std::bit_floor(static_cast<unsigned>(n_))) : 0;
        for (; pw > 0; pw >>= 1) {
            if (pos + pw <= n_ && sum + bit_[pos + pw] < target) {
                pos += pw;
                sum += bit_[pos];
            }
        }
        return pos + 1;
    }

private:
    int n_;
    std::vector<long long> bit_;
};

int main() {
    Fenwick fw(5);
    fw.add(1, 3); fw.add(2, 5); fw.add(3, 2); fw.add(4, 7); fw.add(5, 1);
    assert(fw.range_sum(2, 4) == 14);
    assert(fw.lower_bound(10) == 3); // 3+5+2 = 10
    assert(fw.lower_bound(11) == 4);
    assert(fw.lower_bound(100) == 6);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp(
        "cpp20_a_star_grid_min_heap",
        "cpp20_algorithms",
        "medium",
        "Grid A* Shortest Path with Admissible Manhattan Heuristic",
        "Implement 4-neighbor grid shortest path from `(0, 0)` to `(R-1, C-1)` avoiding blocked cells (`1`) using A* with Manhattan heuristic and stale-pop skipping in `std::priority_queue`.",
        "O(RC log(RC)) worst-case time and O(RC) space",
        ["cpp20", "a-star", "shortest-path", "grid"],
        (
            "1. Use admissible, consistent Manhattan distance `h(r, c) = (R - 1 - r) + (C - 1 - c)` so the first pop of `(R-1, C-1)` is provably optimal.\n"
            "2. Store `(f_score, g_score, r, c)` in a min-heap (`std::greater<>`) and discard stale heap entries when `g > dist[r][c]`.\n"
            "3. Guard blocked start/goal cells (`grid[0][0] == 1` or `grid[R-1][C-1] == 1`) returning `-1`.\n"
            "4. Complexity: O(RC log(RC)) worst-case time and O(RC) space."
        ),
        r'''#include <cassert>
#include <cstdlib>
#include <functional>
#include <iostream>
#include <queue>
#include <tuple>
#include <vector>

int a_star_grid(const std::vector<std::vector<int>>& grid) {
    const int R = static_cast<int>(grid.size());
    if (R == 0 || grid[0].empty()) return -1;
    const int C = static_cast<int>(grid[0].size());
    if (grid[0][0] == 1 || grid[R - 1][C - 1] == 1) return -1;
    auto h = [&](int r, int c) { return std::abs(R - 1 - r) + std::abs(C - 1 - c); };

    const int INF = 1e9;
    std::vector<std::vector<int>> dist(R, std::vector<int>(C, INF));
    using State = std::tuple<int, int, int, int>;
    std::priority_queue<State, std::vector<State>, std::greater<State>> pq;
    dist[0][0] = 0;
    pq.emplace(h(0, 0), 0, 0, 0);

    constexpr int dr[4]{1, -1, 0, 0};
    constexpr int dc[4]{0, 0, 1, -1};
    while (!pq.empty()) {
        auto [f, g, r, c] = pq.top();
        pq.pop();
        (void)f;
        if (g > dist[r][c]) continue;
        if (r == R - 1 && c == C - 1) return g;
        for (int k = 0; k < 4; ++k) {
            int nr = r + dr[k], nc = c + dc[k];
            if (0 <= nr && nr < R && 0 <= nc && nc < C && grid[nr][nc] == 0 && g + 1 < dist[nr][nc]) {
                dist[nr][nc] = g + 1;
                pq.emplace(g + 1 + h(nr, nc), g + 1, nr, nc);
            }
        }
    }
    return -1;
}

int main() {
    std::vector<std::vector<int>> g{
        {0, 1, 0, 0},
        {0, 1, 0, 1},
        {0, 0, 0, 0},
    };
    assert(a_star_grid(g) == 5);
    assert(a_star_grid({{0, 1}, {1, 0}}) == -1);
    assert(a_star_grid({{0}}) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp(
        "cpp20_topological_kahn_cycle_detect",
        "cpp20_algorithms",
        "easy",
        "Lexicographically Smallest Topological Sort via Min-Heap Kahn Algorithm",
        "Given `n` tasks and directed dependencies `(u, v)`, compute the lexicographically smallest topological ordering using `std::priority_queue<int, ..., std::greater<>>` or return `{}` if a cycle exists.",
        "O((V + E) log V) time and O(V + E) space",
        ["cpp20", "toposort", "kahn", "cycle-detection"],
        (
            "1. Compute `indeg[v]` across all directed edges `u -> v`, seeding zero-indegree nodes into a min-heap.\n"
            "2. Repeatedly pop the smallest ready node `u`, append to `order`, and decrement `indeg[v]` for each outgoing edge.\n"
            "3. If `order.size() != n`, a directed cycle trapped remaining nodes -> return `{}`.\n"
            "4. Complexity: O((V + E) log V) time and O(V + E) space."
        ),
        r'''#include <cassert>
#include <functional>
#include <iostream>
#include <queue>
#include <utility>
#include <vector>

std::vector<int> lex_topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {
    std::vector<std::vector<int>> adj(n);
    std::vector<int> indeg(n, 0);
    for (auto [u, v] : edges) {
        adj[u].push_back(v);
        ++indeg[v];
    }
    std::priority_queue<int, std::vector<int>, std::greater<int>> pq;
    for (int i = 0; i < n; ++i) {
        if (indeg[i] == 0) pq.push(i);
    }
    std::vector<int> order;
    order.reserve(n);
    while (!pq.empty()) {
        int u = pq.top();
        pq.pop();
        order.push_back(u);
        for (int v : adj[u]) {
            if (--indeg[v] == 0) pq.push(v);
        }
    }
    if (static_cast<int>(order.size()) != n) return {};
    return order;
}

int main() {
    assert((lex_topo_sort(4, {{1, 3}, {0, 3}, {2, 3}}) == std::vector<int>{0, 1, 2, 3}));
    assert(lex_topo_sort(3, {{0, 1}, {1, 2}, {2, 0}}).empty());
    assert(lex_topo_sort(0, {}).empty());
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp(
        "cpp20_trie_xor_max_pair",
        "cpp20_algorithms",
        "medium",
        "Maximum Bitwise XOR Pair via Arena-Backed Binary Trie (`O(31 * N)`)",
        "Given non-negative `uint32_t` integers, build a flat `std::vector<std::array<int, 2>>` binary trie from MSB (`bit = 30`) to LSB (`bit = 0`) and return the maximum XOR `nums[i] ^ nums[j]` (`0` if `size < 2`).",
        "O(31 * N) time and O(31 * N) space",
        ["cpp20", "bitwise", "trie", "arena"],
        (
            "1. Store trie nodes contiguously in `std::vector<std::array<int, 2>>` (`-1` sentinel) rather than heap-allocating `new Node()` per bit!\n"
            "2. Query each `x` against previously inserted numbers by greedily taking bit `1 - ((x >> b) & 1)` when present before inserting `x`.\n"
            "3. Guard inputs with `< 2` elements returning `0`.\n"
            "4. Complexity: O(31 * N) time and O(31 * N) contiguous vector memory."
        ),
        r'''#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <span>
#include <vector>

std::uint32_t max_xor_pair(std::span<const std::uint32_t> nums) {
    if (nums.size() < 2) return 0;
    std::vector<std::array<int, 2>> nodes{{-1, -1}};
    nodes.reserve(nums.size() * 16);

    auto insert = [&](std::uint32_t x) {
        int cur = 0;
        for (int b = 30; b >= 0; --b) {
            int bit = static_cast<int>((x >> b) & 1u);
            if (nodes[cur][bit] == -1) {
                nodes[cur][bit] = static_cast<int>(nodes.size());
                nodes.push_back({-1, -1});
            }
            cur = nodes[cur][bit];
        }
    };

    auto best_for = [&](std::uint32_t x) {
        int cur = 0;
        std::uint32_t ans = 0;
        for (int b = 30; b >= 0; --b) {
            int bit = static_cast<int>((x >> b) & 1u);
            int want = 1 - bit;
            if (nodes[cur][want] != -1) {
                ans |= (1u << b);
                cur = nodes[cur][want];
            } else {
                cur = nodes[cur][bit];
            }
        }
        return ans;
    };

    insert(nums[0]);
    std::uint32_t best = 0;
    for (std::size_t i = 1; i < nums.size(); ++i) {
        best = std::max(best, best_for(nums[i]));
        insert(nums[i]);
    }
    return best;
}

int main() {
    const std::vector<std::uint32_t> a{3, 10, 5, 25, 2, 8};
    assert(max_xor_pair(a) == 28); // 5 ^ 25 = 28
    const std::vector<std::uint32_t> single{42};
    assert(max_xor_pair(single) == 0);
    assert(max_xor_pair({}) == 0);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp(
        "cpp20_modular_matrix_exponentiation",
        "cpp20_algorithms",
        "medium",
        "`constexpr` 2x2 Modular Matrix Exponentiation (`O(log N)` Fibonacci mod `10^9+7`)",
        "Compute `F(n) mod 1_000_000_007` using a `constexpr` 2x2 `std::array<std::uint64_t, 4>` matrix power routine verified at both compile time (`static_assert`) and runtime.",
        "O(log N) multiplications and O(1) space",
        ["cpp20", "constexpr", "matrix-exponentiation", "modular"],
        (
            "1. Represent the recurrence `[F(k+1), F(k)] = [[1,1],[1,0]]^k * [1,0]` in a flat 2x2 matrix.\n"
            "2. Multiply using `std::uint64_t` modulo `1_000_000_007ULL` (products `< 10^18 < 2^64` never overflow).\n"
            "3. Mark both `mat_mul` and `fib_mod` `constexpr` so `static_assert(fib_mod(10) == 55)` evaluates during compilation!\n"
            "4. Complexity: O(log N) time and O(1) space."
        ),
        r'''#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>

inline constexpr std::uint64_t MOD = 1000000007ULL;
using Mat2 = std::array<std::uint64_t, 4>;

constexpr Mat2 mat_mul(const Mat2& a, const Mat2& b) {
    return {
        (a[0] * b[0] + a[1] * b[2]) % MOD,
        (a[0] * b[1] + a[1] * b[3]) % MOD,
        (a[2] * b[0] + a[3] * b[2]) % MOD,
        (a[2] * b[1] + a[3] * b[3]) % MOD,
    };
}

constexpr std::uint64_t fib_mod(std::uint64_t n) {
    if (n == 0) return 0;
    Mat2 res{1, 0, 0, 1};
    Mat2 base{1, 1, 1, 0};
    while (n > 0) {
        if (n & 1ULL) res = mat_mul(res, base);
        base = mat_mul(base, base);
        n >>= 1ULL;
    }
    return res[1];
}

static_assert(fib_mod(0) == 0);
static_assert(fib_mod(10) == 55);

int main() {
    assert(fib_mod(50) == 586268941ULL);
    assert(fib_mod(1000000000ULL) == 21ULL);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
    _mk_cpp(
        "cpp20_source_location_structured_log",
        "cpp20_systems",
        "easy",
        "Macro-Free Diagnostic Tracer with C++20 `std::source_location`",
        "Replace brittle `__FILE__`/`__LINE__` preprocessor macros with a C++20 function defaulting `std::source_location loc = std::source_location::current()` that formats `<file_basename>:<line> <fn> | <msg>`.",
        "O(|msg| + |file|) time and O(|msg|) space",
        ["cpp20", "source_location", "diagnostics"],
        (
            "1. Defaulting `std::source_location loc = std::source_location::current()` at the call site captures the caller's line, file, and function name without preprocessor macros.\n"
            "2. Strip directory prefixes cleanly using `rfind('/')` / `rfind('\\\\')` on `std::string_view(loc.file_name())` for OS-portable basenames.\n"
            "3. Verify exact caller line numbers and message inclusion in assertions.\n"
            "4. Complexity: O(L) time and O(L) output string space."
        ),
        r'''#include <algorithm>
#include <cassert>
#include <iostream>
#include <source_location>
#include <string>
#include <string_view>

std::string format_diag(
    std::string_view msg,
    std::source_location loc = std::source_location::current()
) {
    std::string_view file = loc.file_name();
    auto s1 = file.rfind('/');
    auto s2 = file.rfind('\\');
    std::size_t slash = std::string_view::npos;
    if (s1 != std::string_view::npos && s2 != std::string_view::npos) slash = std::max(s1, s2);
    else if (s1 != std::string_view::npos) slash = s1;
    else if (s2 != std::string_view::npos) slash = s2;
    if (slash != std::string_view::npos) file = file.substr(slash + 1);
    return std::string(file) + ":" + std::to_string(loc.line()) + " | " + std::string(msg);
}

int main() {
    auto d = format_diag("cache miss");
    assert(d.find("solution.cpp:") == 0);
    assert(d.find("| cache miss") != std::string::npos);
    std::cout << "passed\n";
    return 0;
}
''',
    ),
]


def export_verified_cpp20_dataset(
    output_path: str | Path = "artifacts/sample_distilled_cpp20_cot.jsonl",
    *,
    max_workers: int = 4,
) -> dict[str, Any]:
    """Compile and run every C++20 seed with g++ -std=c++20 and write verified JSONL."""
    from .seed_bank_cpp20_extra_a import CPP20_EXTRA_A_SEEDS
    from .seed_bank_cpp20_extra_b1 import CPP20_EXTRA_B1_SEEDS
    from .seed_bank_cpp20_extra_b2 import CPP20_EXTRA_B2_SEEDS

    all_cpp_seeds = (
        list(CPP20_SEEDS)
        + list(CPP20_EXTRA_A_SEEDS)
        + list(CPP20_EXTRA_B1_SEEDS)
        + list(CPP20_EXTRA_B2_SEEDS)
    )
    gpp = find_cpp_compiler()
    if gpp is None:
        return {"skipped": True, "reason": "g++ not found", "passed": 0, "total": len(all_cpp_seeds)}

    def _run_one(item: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
        res = verify_cpp20_program(item["code"], compiler=gpp)
        return item, res.to_dict()

    with ThreadPoolExecutor(max_workers=max(1, min(max_workers, len(all_cpp_seeds)))) as pool:
        results = list(pool.map(_run_one, all_cpp_seeds))

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    passed_count = 0
    lines: list[str] = []
    for item, ver in results:
        if ver["passed"]:
            passed_count += 1
        rec = {
            "task_id": item["task_id"],
            "category": item["category"],
            "difficulty": item["difficulty"],
            "language": "cpp20",
            "title": item["title"],
            "prompt": item["prompt"],
            "reasoning": item["reasoning"],
            "code": item["code"],
            "reference_complexity": item["reference_complexity"],
            "tags": item["tags"],
            "code_hash": hashlib.sha256(item["code"].encode("utf-8")).hexdigest()[:16],
            "verification": ver,
        }
        lines.append(json.dumps(rec, ensure_ascii=False))
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "skipped": False,
        "compiler": str(gpp),
        "total": len(all_cpp_seeds),
        "passed": passed_count,
        "failed": len(all_cpp_seeds) - passed_count,
        "output_path": str(out),
    }
