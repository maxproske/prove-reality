#pragma once
#include "circuit.hpp"
#include <functional>
#include <limits>
#include <sstream>
#include <tuple>
#include <unordered_map>
struct DD {
  // Complemented references. A shared table contains nodes with regular low
  // edges.
  using B = uint32_t;
  struct Node {
    B var, lo, hi;
    bool operator==(const Node &) const = default;
  };
  struct H {
    static uint64_t smear(uint64_t x) {
      x ^= x >> 30;
      x *= 0xbf58476d1ce4e5b9ull;
      x ^= x >> 27;
      x *= 0x94d049bb133111ebull;
      x ^= x >> 31;
      return x;
    }
    size_t operator()(const Node &n) const {
      return smear((uint64_t(n.lo) << 32 | n.hi) ^
                   (n.var * 0x9e3779b97f4a7c15ull));
    }
    size_t operator()(uint64_t x) const { return smear(x); }
  };
  vector<Node> nodes;
  unordered_map<Node, B, H> unique;
  unordered_map<uint64_t, B, H> cache, reduce;
  size_t operations = 0, misses = 0;
  DD() { reset(); }
  void reset() {
    nodes.clear();
    unique.clear();
    cache.clear();
    reduce.clear();
    nodes.push_back({~0u, 0, 1});
    operations = misses = 0;
  }
  B node(B v, B a, B b) {
    if (a == b)
      return a;
    B inv = a & 1u;
    Node x{v, a ^ inv, b ^ inv};
    auto [it, fresh] = unique.try_emplace(x, B(nodes.size()) * 2);
    if (fresh) {
      assert(nodes.size() < 5000000);
      nodes.push_back(x);
    }
    return it->second ^ inv;
  }
  B var(B v) { return node(v, 0, 1); }
  B both(B a, B b) {
    operations++;
    if (a == 0 || b == 0 || (a ^ b) == 1)
      return 0;
    if (a == 1 || a == b)
      return b;
    if (b == 1)
      return a;
    if (a > b)
      swap(a, b);
    uint64_t key = uint64_t(a) << 32 | b;
    auto it = cache.find(key);
    if (it != cache.end())
      return it->second;
    misses++;
    auto l = nodes[a / 2], r = nodes[b / 2];
    auto top = min(l.var, r.var);
    B u = both(l.var == top ? l.lo ^ (a & 1) : a,
               r.var == top ? r.lo ^ (b & 1) : b);
    B v = both(l.var == top ? l.hi ^ (a & 1) : a,
               r.var == top ? r.hi ^ (b & 1) : b);
    B res = node(top, u, v);
    cache.emplace(key, res);
    return res;
  }
  B constrain(B a, B ctx) {
    if (a < 2 || ctx == 1)
      return a;
    if (a & 1)
      return constrain(a ^ 1, ctx) ^ 1;
    if (a == ctx)
      return 1;
    if ((a ^ ctx) == 1)
      return 0;
    assert(ctx);
    uint64_t key = uint64_t(a) << 32 | ctx;
    auto it = reduce.find(key);
    if (it != reduce.end())
      return it->second;
    auto x = nodes[a / 2], c = nodes[ctx / 2];
    B ans;
    B l = c.lo ^ (ctx & 1), h = c.hi ^ (ctx & 1);
    if (c.var < x.var)
      ans = constrain(a, either(l, h));
    else if (c.var == x.var && !l)
      ans = constrain(x.hi, h);
    else if (c.var == x.var && !h)
      ans = constrain(x.lo, l);
    else {
      B y = constrain(x.lo, c.var == x.var ? l : ctx);
      B z = constrain(x.hi, c.var == x.var ? h : ctx);
      ans = node(x.var, y, z);
    }
    reduce.emplace(key, ans);
    return ans;
  }
  B either(B a, B b) { return both(a ^ 1, b ^ 1) ^ 1; }
  B ite(B s, B y, B n) {
    return y == n ? y : either(both(s, y), both(s ^ 1, n));
  }
  B diff(B a, B b) { return ite(a, b ^ 1, b); }
  vector<bool> one(B f) {
    assert(f);
    vector<bool> z(512, false);
    while (f >= 2) {
      auto [v, l, r] = nodes[f / 2];
      l ^= f & 1;
      r ^= f & 1;
      if (l)
        f = l;
      else {
        z[v] = true;
        f = r;
      }
    }
    assert(f == 1);
    return z;
  }
  bool eval(B f, const vector<bool> &x) {
    while (f >= 2) {
      auto [v, l, r] = nodes[f / 2];
      f = (x[v] ? r : l) ^ (f & 1);
    }
    return f;
  }
};
static DD dd;
using B = DD::B;
B both(B a, B b) { return dd.both(a, b); }
B either(B a, B b) { return dd.either(a, b); }
B diff(B a, B b) { return dd.diff(a, b); }
B ite(B s, B y, B n) { return dd.ite(s, y, n); }
struct Pair {
  B z, o;
  bool operator==(const Pair &) const = default;
};
constexpr Pair xbit{1, 1};
constexpr Pair exact(B v) { return {v ^ 1, v}; }
struct Dual {
  B care = 1;
  using T = Pair;
  T lo() { return exact(0); }
  T hi() { return exact(1); }
  T neg(T x) { return {x.o, x.z}; }
  T land(T x, T y) {
    if (x == lo() || y == lo())
      return lo();
    if (x == hi())
      return y;
    if (y == hi())
      return x;
    if (x == y)
      return x;
    B z = either(x.z, y.z), o = both(x.o, y.o);
    if (care != 1) {
      z = dd.constrain(z, care);
      o = dd.constrain(o, care);
    }
    return {z, o};
  }
};
struct W {
  B f[16]{};
  W(unsigned val = 0) {
    for (int i = 0; i < 16; i++)
      f[i] = val >> i & 1;
  }
  B &operator[](int i) { return f[i]; }
  B operator[](int i) const { return f[i]; }
  W low(int w = 8) const {
    W r = *this;
    for (int i = w; i < 16; i++)
      r[i] = 0;
    return r;
  }
  W operator>>(int j) const {
    W r;
    for (int i = 0; i + j < 16; i++)
      r[i] = f[i + j];
    return r;
  }
  W operator<<(int j) const {
    W r;
    for (int i = j; i < 16; i++)
      r[i] = f[i - j];
    return r;
  }
  W operator|(const W &y) const {
    W r;
    for (int i = 0; i < 16; i++)
      r[i] = either(f[i], y[i]);
    return r;
  }
  W operator&(const W &y) const {
    W r;
    for (int i = 0; i < 16; i++)
      r[i] = both(f[i], y[i]);
    return r;
  }
  W operator^(const W &y) const {
    W r;
    for (int i = 0; i < 16; i++)
      r[i] = diff(f[i], y[i]);
    return r;
  }
  W add(const W &y, B c = 0, int w = 16) const {
    W r;
    for (int i = 0; i < w; i++) {
      B d = diff(f[i], y[i]);
      r[i] = diff(d, c);
      c = ite(d, c, y[i]);
    }
    return r;
  }
  W operator+(const W &y) const { return add(y); }
  W operator-(const W &y) const { return add(y ^ 65535, 1); }
  B eq(const W &y) const {
    B r = 1;
    for (int i = 15; i >= 0; i--)
      r = both(r, diff(f[i], y[i]) ^ 1);
    return r;
  }
  B ge(const W &y) const {
    B r = 1;
    for (int i = 0; i < 16; i++)
      r = ite(diff(f[i], y[i]), f[i], r);
    return r;
  }
  unsigned eval(const vector<bool> &x) const {
    unsigned r = 0;
    for (int i = 0; i < 16; i++)
      r |= int(dd.eval(f[i], x)) << i;
    return r;
  }
};
W choose(B s, W y, W n) {
  W r;
  for (int i = 0; i < 16; i++)
    r[i] = ite(s, y[i], n[i]);
  return r;
}
W word(W low, W high) { return low.low() | (high << 8); }
W bitword(B b) {
  W v;
  v[0] = b;
  return v;
}
W symword(int k, int w = 8) {
  W y;
  for (int i = 0; i < w; i++)
    y[i] = dd.var(16 + i * 20 + k);
  return y;
}
struct Arch {
  W a = symword(0), x = symword(1), y = symword(2), s = symword(3),
    pc = symword(4, 16);
  B c = dd.var(0), z = dd.var(1), i = dd.var(2), d = dd.var(3), v = dd.var(4),
    n = dd.var(5);
  array<B, 54> pack() const {
    array<B, 54> bits{};
    int k = 0;
    for (auto w : {a, x, y, s})
      for (int h = 0; h < 8; h++)
        bits[k++] = w[h];
    for (auto f : {c, z, i, d, v, n})
      bits[k++] = f;
    for (int h = 0; h < 16; h++)
      bits[k++] = pc[h];
    return bits;
  }
  void nz(W v) {
    z = v.eq(0);
    n = v[7];
  }
  void print(const vector<bool> &q) {
    printf("A%02x X%02x Y%02x S%02x PC1=%04x ", a.eval(q), x.eval(q), y.eval(q),
           s.eval(q), pc.eval(q));
    for (B f : {c, z, i, d, v, n})
      printf("%d", dd.eval(f, q));
  }
};
