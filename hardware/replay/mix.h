// Optional aggregate meter for link.c. Nothing here drives either chip.
// Count half-colour periods in [countdown expiry, crossing write).
// Check the volume latches and individual shunt gates, not the level
// of a floating output pin. No sound stream is recorded.
#include <assert.h>

static struct {
  int from, to, last[2], written[2], received[2], strobe[2], value[2];
  int samples, intervals, bins[31], joint, changes, level;
} mix;

static void mix_ram(int k, int old, int next) {
  if (k == 13 && old == 1 && !next) {
    assert(!mix.from);
    mix.from = ticks;
  }
  if (k == 58 && old < 97 && next >= 97) {
    assert(mix.from && !mix.to);
    mix.to = ticks;
  }
}

static void mix_bus(int addr, int d) {
  int i = (addr & 63) - 25;
  if (i == 0 || i == 1) {
    assert(mix.received[i] == mix.written[i]);
    mix.value[i] = d & 15;
    mix.written[i]++;
  }
}

static void volume(int i, int on, int v) {
  if (on) {
    if (!mix.strobe[i])
      mix.received[i]++;
    assert(mix.received[i] == mix.written[i] && mix.value[i] == v);
  } else if (mix.samples)
    assert(mix.last[i] == v);
  mix.last[i] = v;
  mix.strobe[i] = on;
}

static void mix_sample(void) {
#define gate(n) isNodeHigh(s, n)
  int a = gate(347) + 2 * gate(909) + 4 * gate(2207) + 8 * gate(959);
  int b = gate(472) + 2 * gate(706) + 4 * gate(1378) + 8 * gate(1166);
  volume(0, rd(AUDV0), a);
  volume(1, rd(AUDV1), b);
  assert(!rd(AUDV0) || !rd(AUDV1));
  int x = rd(AU0_30k) + 2 * rd(AU0_15k) + 4 * rd(AU0_7_5k) + 8 * rd(AU0_3_75k);
  int y = rd(AU1_30k) + 2 * rd(AU1_15k) + 4 * rd(AU1_7_5k) + 8 * rd(AU1_3_75k);
  // Sim2600's AU0 is downstream of AUDV1. AU1 follows AUDV0.
  assert(x == (gate(1553) ? 0 : b));
  assert(y == (gate(1287) ? 0 : a));
#undef gate
  mix.samples++;
  if (mix.from && !mix.to) {
    mix.bins[x + y]++;
    mix.joint += x && y;
    mix.changes += mix.intervals && mix.level != x + y;
    mix.intervals++;
    mix.level = x + y;
  }
}

static void mix_report(void) {
  assert(mix.from == 3659871 && mix.to == 10270741);
  for (int i = 0; i < 2; i++)
    assert(mix.written[i] && mix.received[i] == mix.written[i]);
  printf("mixer samples %d writes %d %d both %d changes %d\n", mix.samples,
         mix.written[0], mix.written[1], mix.joint, mix.changes);
  int total = 0;
  for (int i = 0; i <= 30; i++) {
    total += mix.bins[i];
    if (mix.bins[i])
      printf("mixer level %d intervals %d\n", i, mix.bins[i]);
  }
  assert(total == 6 * (mix.to - mix.from));
}
