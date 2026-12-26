#include "types.h"
#include "netlist_sim.h"
#include "tia.h"

#include <stdio.h>
#include <stdlib.h>
static void *s;
#define rd(n) isNodeHigh(s, PAD_##n)
#define set(n, b) setNode(s, PAD_##n, (b))
void init(void) {
  s = setupNodesAndTransistors(tr, pu, 2660, 4535, PAD_VSS, PAD_VCC);
  set(CS3, 1);
  set(CS0, 1);
  set(CS1, 1);
  set(CS2, 0);
  set(del, 1);
  set(R_W, 1);
  set(I0, 1);
  set(I1, 1);
  set(I2, 1);
  set(I3, 1);
  set(I4, 1);
  set(I5, 1);
  set(CLK2, 1);
  set(CLK0, 0);
  stabilizeChip(s);
}
unsigned lum(void) {
  return 7 - (rd(L0_lowCtrl) + 2 * rd(L1_lowCtrl) + 4 * rd(L2_lowCtrl));
}
static nodenum_t ab[] = {PAD_AB0, PAD_AB1, PAD_AB2, PAD_AB3, PAD_AB4, PAD_AB5};
static nodenum_t db[] = {PAD_DB0, PAD_DB1, PAD_DB2, PAD_DB3,
                         PAD_DB4, PAD_DB5, PAD_DB6, PAD_DB7};
#include "perfect6502.c"
#include <assert.h>
static unsigned char ram[128], cart[2048], keys[509];
static int loads, anchors, last_load, min_gap, wraps, collisions;
static int ticks, edge = 1024, divider = 1024, frame, ins, waits, active;
static int readByte(int a) {
  if (a & 4096)
    return cart[a & 2047];
  if ((a & 640) == 128)
    return ram[a & 127];
  assert(frame <= 508);
  switch (a) {
  case 0x284: {
    // RIOT is a behavioral timer model, including its post-underflow read.
    if (ticks < edge)
      return ((edge - 1 - ticks) / divider) & 255;
    wraps++;
    int v = 255 - (ticks - edge) % 256;
    if (v != 255) {
#ifdef FREE_RUNNING
      edge = ticks + divider - (ticks - edge) % divider + v * divider;
#else
      edge = ticks + 1 + v * divider;
#endif
    }
    return v;
  }
  case 0x282:
    return 255 - (keys[frame] & 1);
  case 0x280:
    return 255 - 32 * (keys[frame] & 2);
  case 12:
  case 13:
    return 12;
  default:
    return a % 64;
  }
}
static void address(unsigned a, int w) {
  set(R_W, !w);
  writeNodes(s, 6, ab, a & 63);
  set(CS3, (a >> 7) & 1);
  set(CS0, (a >> 12) & 1);
}
// A free-running prescaler at startup shifts the first frame by five
// scanlines. Keep the same video interval relative to the game.
#ifdef FREE_RUNNING
#define LIMIT 10291245
#define START 3550380
#define INSTRUCTIONS 2581177
#define ACTIVE 8225994
#define WAITS 2065251
#else
#define LIMIT 10290865
#define START 3550000
#define INSTRUCTIONS 2581055
#define ACTIVE 8225567
#define WAITS 2065298
#endif
int main(int argc, char **argv) {
  assert(argc == 2 || argc == 3);
  FILE *rom = fopen(argv[1], "rb"),
       *gold = argc == 3 ? fopen(argv[2], "rb") : NULL,
       *output = fopen("dual.bin", "wb");
  assert(rom && (argc == 2 || gold) && output &&
         fread(cart, 1, 2048, rom) == 2048 && fgetc(rom) == EOF);
  for (int i = 0; i < 508; i++)
    assert(scanf("%hhu", &keys[i]) == 1);
  init();
  fprintf(stderr, "TIA initialized\n");
  // Start the CPU on its own, then synchronize at the reset vector.
  void *cpu = initAndResetChip();
  step(cpu);
  for (int k = 0; k < 8; k++) {
    unsigned a = readAddressBus(cpu);
    if (k >= 6)
      assert(a == 0xfffc + k - 6);
    memory[a] = readByte(a & 8191);
    step(cpu);
    step(cpu);
  }
  assert(readAddressBus(cpu) == 0xf000);
  int last = rd(PH0), nc = 0, addr = 0, w = 0, d = 0, sync = 0, stall = 0,
      limit = LIMIT, fires = 0;
  for (int i = 0;; i++) {
    // Let the horizontal counter settle into the chosen line phase.
    if (nc > 108)
      set(CLK2, isNodeHigh(cpu, 1163));
    else
      set(CLK2, !rd(PH0));
    set(CLK0, !rd(CLK0));
    int ph = rd(PH0);
    if (!ph && last) {
      nc++;
      if (nc > 109) {
        step(cpu);
        if (stall) {
          waits++;
          if (readAddressBus(cpu) != addr || !readRW(cpu)) {
            fprintf(stderr, "slipped %d %x %x\n", ticks, addr,
                    readAddressBus(cpu));
            return 3;
          }
        } else {
          // Optional comparison only. No simulated input comes from this file.
          if (gold) {
            unsigned char row[] = {addr,         addr >> 8,   d,
                                   2 * sync + w, readSP(cpu), readA(cpu),
                                   readX(cpu),   readY(cpu),  readP(cpu)};
            unsigned char ref[9];
            assert(fread(ref, 1, 9, gold) == 9);
            for (int j = 0; j < 9; j++)
              if (ref[j] != row[j]) {
                fprintf(stderr,
                        "diff tick %d active %d col %d pc %04x addr %04x want "
                        "%02x got %02x waits %d\n",
                        ticks, active, j, readAddressBus(cpu), addr, ref[j],
                        row[j], waits);
                return 2;
              }
          }
          active++;
          ins += sync;
        }
        if (ticks % 1000000 == 0) {
          fprintf(stderr, "ticks %d active %d frames %d fires %d\n", ticks,
                  active, frame, fires);
        }
        if (ticks == limit)
          break;
      }
      if (nc > 108) {
        addr = readAddressBus(cpu);
        w = !readRW(cpu);
        sync = isNodeHigh(cpu, 539);
        address(addr, w);
        if (!w)
          memory[addr] = readByte(addr & 8191);
      }
    }
    if (ph && !last && nc > 108) {
      // The TIA drives the CPU hold and the high trigger bit.
      stall = rd(RDY_lowCtrl);
      setNode(cpu, rdy, !stall);
      if (!w && ((addr & 8191) == 12 || (addr & 8191) == 13)) {
        int hi = rd(DB7_drvHi), lo = rd(DB7_drvLo);
        assert(hi != lo);
        memory[addr] = 12 | (hi << 7);
        fires++;
      }
      step(cpu);
      d = readDataBus(cpu);
      ticks++;
      if (w) {
        assert(!stall);
        int a = addr & 8191;
        if ((a & 640) == 128) {
          int k = a & 127;
          if ((k == 13 && ram[k] == 1 && !d) || (k == 64 && !ram[k] && d) ||
              (k == 66 && !ram[k] && d) ||
              (k == 58 && ram[k] < 97 && d >= 97) || (k == 82 && !ram[k] && d))
            printf("event %d %d %02x %02x %02x\n", frame, ticks, k + 128,
                   ram[k], d);
          ram[k] = d;
        } else if (!(a & 128)) {
          writeNodes(s, 8, db, d);
          if (a % 64 == 0 && (d & 2)) {
            frame++;
            if (frame >= 176)
              printf("frame %d tick %d clock %02x%02x%02x off %d distance %d "
                     "dq %d other %02x%02x%02x off %d distance %d dq %d\n",
                     frame, ticks, ram[51], ram[53], ram[55], ram[82],
                     256 * ram[58] + ram[66], ram[84], ram[52], ram[54],
                     ram[56], ram[83], 256 * ram[59] + ram[67], ram[85]);
            assert(frame <= 508);
            set(I4, !(keys[frame] & 4));
          }
        } else {
          assert(a == 0x296);
          if (loads && ticks - 1 >= edge && (ticks - 1 - edge) % 256 == 0)
            collisions++;
          loads++;
          assert(d == 25 || d == 33);
          if (d == 25) {
            int gap = ticks - last_load;
            if (anchors && (!min_gap || gap < min_gap))
              min_gap = gap;
            last_load = ticks;
            anchors++;
          }
          divider = 64;
          edge = ticks + 64 * d;
        }
      }
    }
    last = ph;
    if (nc > 108 && rd(CLK0) && nc - 108 >= START) {
      int color = rd(COLCNT_T0) + 2 * rd(COLCNT_T1) + 4 * rd(COLCNT_T2) +
                  8 * rd(COLCNT_T3);
      fputc((rd(BL_lowCtrl) << 7) | (color << 3) | lum(), output);
    }
  }
  printf("loads %d anchors %d minimum %d late_reads %d collisions %d\n",
         loads, anchors, min_gap, wraps, collisions);
  assert(min_gap >= 262 * 76);
  printf("trigger reads %d\n", fires);
  printf("total %d active %d waits %d ins %d frames %d time %02x%02x%02x "
         "distance %d dq %d\n",
         ticks, active, waits, ins, frame, ram[51], ram[53], ram[55],
         256 * ram[58] + ram[66], ram[84]);
  assert(!ferror(output) && fclose(output) == 0);
  // The reference includes the next SYNC as an end marker. Our last
  // transaction ended immediately before that opcode fetch.
  unsigned at = readAddressBus(cpu);
  assert(at == 0xf016 && readRW(cpu) && isNodeHigh(cpu, 539));
  if (gold) {
    unsigned char row[] = {at, at >> 8, cart[at & 2047], 2, readSP(cpu),
                           readA(cpu), readX(cpu), readY(cpu), readP(cpu)};
    for (int i = 0; i < 9; ++i)
      assert(fgetc(gold) == row[i]);
    assert(fgetc(gold) == EOF && !ferror(gold));
  }
  assert(frame == 508 && ins == INSTRUCTIONS && active == ACTIVE &&
         waits == WAITS);
  assert(!ram[84] && ram[82] == 1 && ram[51] == 5 && ram[53] == 0x57 &&
         ram[55] == 0x78 && ram[58] >= 97);
}
