// A local, cold-start transition cache for link.c. Build this file in
// place of solver.c. No data from a different run or emulator is used.
#define REPLAY_MEMO 1
#define setNode plainSetNode
#define writeNodes plainWriteNodes
#include "solver.c"
#undef setNode
#undef writeNodes
#ifndef OBSERVED_SOLVER
#error Run prepare.py with the pinned perfect6502 solver before building memo.c
#endif

// One transition settles a particular ordered work list on one chip.
// A changed node is always read before it is written. Store all the
// input bits consulted by the reference solve, plus the exact XOR of
// its changes. Applying that XOR keeps unobserved charge intact.
enum { WORDS = 42, KINDS = 6, GROUPS = 512, SLOTS = 32768 };
#ifndef REPLAY_CAPACITY
#define REPLAY_CAPACITY 1048576
#endif
typedef struct {
  bitmap_t before[WORDS], mask[WORDS], delta[WORDS];
  bitmap_t pins, driven;
} Transition;

// Negative indices name leaves. A positive index asks one question
// about a node or external drive. The tree and the hot predictors are
// only hints. Every hit must pass the full masked comparison.
typedef struct {
  int bit, child[2];
} Fork;

typedef struct {
  Transition *table;
  Fork *tree;
  int *next;
  int used, branches, phase;
  int roots[KINDS][GROUPS], recent[KINDS][GROUPS];
  int prior[2], hint[KINDS][SLOTS];
  // The first drive of a pin changes which pulls can vary. Invalidate
  // all old entries then. A driven input always has complementary pulls.
  int count, number[2660], external[64];
  bitmap_t pins;
  int bus_size[2];
  nodenum_t bus[2][8];
} Cache;

static Cache cpu_cache, tia_cache;

static void flush(Cache *c) {
  memset(c->roots, 0, sizeof(c->roots));
  memset(c->recent, 0, sizeof(c->recent));
  memset(c->hint, 0, sizeof(c->hint));
  memset(c->prior, 0, sizeof(c->prior));
  if (c->next)
    memset(c->next, 0, (c->used + 1) * sizeof(*c->next));
  c->used = c->branches = 0;
}

static void init_cache(Cache *c) {
  c->table = calloc(REPLAY_CAPACITY, sizeof(*c->table));
  c->tree = calloc(REPLAY_CAPACITY, sizeof(*c->tree));
  c->next = calloc(REPLAY_CAPACITY, sizeof(*c->next));
  if (!c->table || !c->tree || !c->next)
    abort();
}

static inline Cache *cache(state_t *s) {
  assert(s->nodes == 1725 || s->nodes == 2660);
  return s->nodes == 1725 ? &cpu_cache : &tia_cache;
}

static inline void drive_pin(state_t *s, Cache *c, nodenum_t n, BOOL b) {
  int id = c->number[n];
  if (!id) {
    if (c->used)
      flush(c);
    assert(c->count < 64);
    c->external[c->count++] = n;
    c->number[n] = id = c->count;
  }
  set_bitmap(&c->pins, id - 1, b);
  set_nodes_pullup(s, n, b);
  set_nodes_pulldown(s, n, !b);
  listout_add(s, n);
}

// An unchanged drive can skip even the cache when no channel conducts
// to the pin. The original solver would visit that singleton, set the
// same value and queue nothing. Test live gates, including VCC gates.
static inline int idle(state_t *s, nodenum_t n, BOOL v) {
  if (get_nodes_value(s, n) != v || get_nodes_pullup(s, n) != v ||
      get_nodes_pulldown(s, n) != !v)
    return 0;
  for (int i = s->nodes_c1c2offset[n]; i < s->nodes_c1c2offset[n + 1]; ++i)
    if (get_nodes_value(s, s->nodes_c1c2s[i].gate))
      return 0;
  return 1;
}

static inline int reuse(Transition *e, state_t *s, bitmap_t pins, int words) {
  bitmap_t *v = s->nodes_value;
  bitmap_t any = (pins ^ e->pins) & e->driven;
  for (int i = 0; i < words; ++i)
    any |= (e->before[i] ^ v[i]) & e->mask[i];
  if (any)
    return 0;
#ifdef REPLAY_AUDIT
  bitmap_t old[WORDS];
  memcpy(old, v, words * sizeof(*v));
  recalcNodeList(s);
  for (int i = 0; i < words; ++i)
    if ((old[i] ^ e->delta[i]) != v[i])
      abort();
#else
  for (int i = 0; i < words; ++i)
    v[i] ^= e->delta[i];
  listout_clear(s);
#endif
  return 1;
}

// Never suppress a warning from a failed solve. A run reaching the
// iteration limit is rejected by the replay driver.
static void learn(Cache *c, state_t *s, int *root, int *branch, int *hot,
                  int kind, int words) {
  if (!c->table)
    init_cache(c);
  if (c->used == REPLAY_CAPACITY - 1) {
    flush(c);
    branch = root;
    // The predictor slot may have been derived from an expired leaf.
    hot = NULL;
  }
  int id = ++c->used;
  Transition *e = c->table + id;
  bitmap_t *v = s->nodes_value;
  if (*branch) {
    Transition *other = c->table - *branch;
    int w = WORDS;
    bitmap_t a = other->pins, diff = (a ^ c->pins) & other->driven;
    if (!diff) {
      for (w = 0; w < words; ++w) {
        a = other->before[w];
        diff = (a ^ v[w]) & other->mask[w];
        if (diff)
          break;
      }
    }
    assert(diff);
    int bit = __builtin_ctzll(diff);
    int side = (a >> bit) & 1;
    Fork *f = c->tree + ++c->branches;
    f->bit = 64 * w + bit;
    f->child[side] = *branch;
    f->child[!side] = -id;
    *branch = c->branches;
  } else {
    *branch = -id;
  }
  if (hot)
    *hot = id;
  if (kind < 2)
    c->prior[kind] = id;
  memcpy(e->before, v, words * sizeof(*v));
  memset(consulted, 0, words * sizeof(*v));
  recalcNodeList(s);
  e->pins = c->pins;
  e->driven = 0;
  for (int j = 0; j < c->count; ++j)
    if (get_bitmap(consulted, c->external[j]))
      e->driven |= ONE << j;
  memcpy(e->mask, consulted, words * sizeof(*v));
  for (int i = 0; i < words; ++i) {
    e->delta[i] = v[i] ^ e->before[i];
    assert(!(e->delta[i] & ~e->mask[i]));
  }
}

static inline void settle(state_t *s, Cache *c, int kind, int group, int words) {
  int *root = &c->roots[kind][group];
  int *hot = &c->recent[kind][group];
  if (c == &cpu_cache && kind < 2 && c->prior[!kind])
    hot = &c->next[c->prior[!kind]];
  else if (kind >= 2) {
    bitmap_t k = c->pins + 0x9345a2ULL * (group + 1);
    hot = &c->hint[kind][(k * 0x9e3779b97f4a7c15ULL) >> 49];
  }
  int id = *hot;
  if (id && reuse(c->table + id, s, c->pins, words)) {
    if (kind < 2)
      c->prior[kind] = id;
    return;
  }
  int *branch = root;
  while (*branch > 0) {
    Fork *f = c->tree + *branch;
    int w = f->bit >> 6;
    bitmap_t v = w == WORDS ? c->pins : s->nodes_value[w];
    branch = &f->child[(v >> (f->bit & 63)) & 1];
  }
  int found = -*branch;
  if (found && found != id && reuse(c->table + found, s, c->pins, words)) {
    *hot = found;
    if (kind < 2)
      c->prior[kind] = found;
    return;
  }
  learn(c, s, root, branch, hot, kind, words);
}

void setNode(state_t *s, nodenum_t n, BOOL b) {
  Cache *c = cache(s);
  if (idle(s, n, b))
    return;
  drive_pin(s, c, n, b);
  if (c == &cpu_cache && n == 1171)
    settle(s, c, b, 0, 27);
  else if (c == &tia_cache && n == 2461) {
    c->phase = (c->phase + 1) % 456;
    settle(s, c, b, c->phase, 42);
  } else if (c == &tia_cache && n == 124)
    settle(s, c, 2 + b, 0, 42);
  else
    recalcNodeList(s);
}

void writeNodes(state_t *s, int count, nodenum_t *pins, int value) {
  Cache *c = cache(s);
  assert(count == 6 || count == 8);
  int bus = count == 8;
  if (!c->bus_size[bus]) {
    c->bus_size[bus] = count;
    memcpy(c->bus[bus], pins, count * sizeof(*pins));
  }
  int same = !memcmp(c->bus[bus], pins, count * sizeof(*pins));
  if (count == 6) {
    int i = 0;
    while (i < count && idle(s, pins[i], (value >> i) & 1))
      ++i;
    if (i == count)
      return;
  }
  for (int i = 0; i < count; ++i)
    drive_pin(s, c, pins[i], (value >> i) & 1);
  if (!same)
    recalcNodeList(s);
  else if (c == &tia_cache)
    settle(s, c, 4 + bus, value & 255, 42);
  else
    settle(s, c, 4 + bus, value & 255, 27);
}
