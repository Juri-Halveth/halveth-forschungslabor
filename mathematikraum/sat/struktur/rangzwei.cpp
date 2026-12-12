// Optional complete enumeration for the 77-product quotient, see Historie.md.
// stdin: 213 quotient columns. stdout: sorted zero-sum index sets of size 1..7.
#include <cstdint>
#include <iostream>
#include <vector>

using Word = std::uint64_t;
struct Triple {
    Word sum;
    int next;
    std::uint8_t a, b, c;
};

constexpr int n = 213;
constexpr int width = 22;
constexpr int triples = n * (n - 1) * (n - 2) / 6;

unsigned bucket(Word x) {
    return static_cast<unsigned>(((x ^ (x >> 23)) * 0x9e3779b97f4a7c15ULL) >> (64 - width));
}

int main() {
    Word r[n];
    for (auto &x : r)
        if (!(std::cin >> x) || x >= (Word{1} << 42)) return 1;
    std::cin >> std::ws;
    if (!std::cin.eof()) return 1;

    std::vector<int> head(1U << width, -1);
    std::vector<Triple> table;
    table.reserve(triples);
    for (int i = 0; i < n; ++i) {
        if (!r[i]) std::cout << i << '\n';
        for (int j = i + 1; j < n; ++j) {
            Word x = r[i] ^ r[j];
            if (!x) std::cout << i << ' ' << j << '\n';
            for (int k = j + 1; k < n; ++k) {
                Word y = x ^ r[k];
                if (!y) std::cout << i << ' ' << j << ' ' << k << '\n';
                auto h = bucket(y);
                table.push_back({y, head[h], std::uint8_t(i), std::uint8_t(j), std::uint8_t(k)});
                head[h] = static_cast<int>(table.size()) - 1;
            }
        }
    }
    if (table.size() != triples) return 2;

    // First three indices strictly smaller than the suffix. Test every collision
    // using the full quotient word. No assumption of a collision-free hash.
    auto join = [&](Word x, int i, int j = -1, int k = -1, int l = -1) {
        for (int p = head[bucket(x)]; p >= 0; p = table[p].next) {
            const auto &t = table[p];
            if (t.sum != x || t.c >= i) continue;
            std::cout << int(t.a) << ' ' << int(t.b) << ' ' << int(t.c) << ' ' << i;
            if (j >= 0) std::cout << ' ' << j;
            if (k >= 0) std::cout << ' ' << k;
            if (l >= 0) std::cout << ' ' << l;
            std::cout << '\n';
        }
    };
    for (int i = 3; i < n; ++i) {
        join(r[i], i);
        for (int j = i + 1; j < n; ++j) {
            Word x = r[i] ^ r[j];
            join(x, i, j);
            for (int k = j + 1; k < n; ++k) {
                Word y = x ^ r[k];
                join(y, i, j, k);
                for (int l = k + 1; l < n; ++l)
                    join(y ^ r[l], i, j, k, l);
            }
        }
    }
    std::cout.flush();
    return std::cout ? 0 : 3;
}
