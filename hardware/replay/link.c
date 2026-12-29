/*
 Copyright (c) 2010,2014 Michael Steil, Brian Silverman, Barry Silverman

 Permission is hereby granted, free of charge, to any person obtaining a copy
 of this software and associated documentation files (the "Software"), to deal
 in the Software without restriction, including without limitation the rights
 to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
 copies of the Software, and to permit persons to whom the Software is
 furnished to do so, subject to the following conditions:

 The above copyright notice and this permission notice shall be included in
 all copies or substantial portions of the Software.

 THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
 OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
 THE SOFTWARE.
 */
// poweron adapts perfect6502 startup to the live TIA clock.
#include "types.h"
#include "netlist_sim.h"
#include "tia.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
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
static unsigned char ram[128], cart[2048], keys[5000];
static int final_frame = 508;
static int loads, anchors, last_load, min_gap, wraps, collisions;
static int ticks, edge = 1024, divider = 1024, frame, ins, waits, active;
#if REPLAY_MIX
#include "mix.h"
#endif
static int readByte(int a) {
  if (a & 4096)
    return cart[a & 2047];
  if ((a & 640) == 128)
    return ram[a & 127];
  assert(frame <= final_frame);
  switch (a) {
  case 0x284: {
    // RIOT is a behavioral timer model, including its post-underflow read.
    if (ticks < edge)
      return ((edge - 1 - ticks) / divider) & 255;
    wraps++;
    int v = 255 - (ticks - edge) % 256;
    if (v != 255)
      edge = ticks + 1 + v * divider;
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
void *poweron(void) {
  /* set up data structures for efficient emulation */
  nodenum_t nodes = sizeof(netlist_6502_node_is_pullup) /
                    sizeof(*netlist_6502_node_is_pullup);
  nodenum_t transistors =
      sizeof(netlist_6502_transdefs) / sizeof(*netlist_6502_transdefs);
  void *state = setupNodesAndTransistors(netlist_6502_transdefs,
                                         netlist_6502_node_is_pullup, nodes,
                                         transistors, vss, vcc);

  setNode(state, res, 0);
  setNode(state, clk0, rd(PH0));
  setNode(state, rdy, 1);
  setNode(state, so, 0);
  setNode(state, irq, 1);
  setNode(state, nmi, 1);

  stabilizeChip(state);

  return state;
}
int main(int argc, char **argv) {
  int upset = argc == 3 && !strcmp(argv[2], "--upset"), struck = 0;
  int pocket = argc == 3 && !strcmp(argv[2], "--pocket");
  int probe = argc == 4 && !strcmp(argv[2], "--reset-delay");
  int line = argc == 4 && !strcmp(argv[2], "--line");
  int drive = line || (argc == 4 && !strcmp(argv[2], "--drive"));
  assert(argc == 2 || argc == 3 || probe || drive);
  int delay = 0, stores = 0;
  int count = 508;
  if (drive) {
    char *end;
    long n = strtol(argv[3], &end, 10);
    if (end == argv[3] || *end || n < 684 || n > 5000 || (line && n != 1172))
      return 2;
    count = (int)n;
    final_frame = line ? 623 : count - 1;
  }
  if (probe) {
    char *end;
    long n = strtol(argv[3], &end, 10);
    if (end == argv[3] || *end || n < 0 || n >= 76)
      return 2;
    delay = (int)n;
  }
  const int boot_end = 108 + delay;
  const int phase = (34 + delay) % 76;
  const int first = (76 - phase) % 76;
  int prior_latch = 0;
  FILE *rom = fopen(argv[1], "rb"),
       *gold = argc == 3 && !pocket && !upset ? fopen(argv[2], "rb") : NULL,
       *output = probe ? NULL : fopen("dual.bin", "wb");
  assert(rom && (argc != 3 || pocket || upset || gold) && (probe || output) &&
         fread(cart, 1, 2048, rom) == 2048 && fgetc(rom) == EOF);
  if (pocket) {
    for (int i = 0; i < 128; i++)
      ram[i] = (unsigned char)(17 * i + 41);
  } else {
    for (int i = 0; i < count; i++)
      assert(scanf("%hhu", &keys[i]) == 1);
  }
  pu[769] = 1;
  init();
  fprintf(stderr, "TIA initialized\n");
  void *cpu = poweron();
  FILE *boot = probe || pocket || drive ? NULL : fopen("boot.bin", "wb");
  assert(probe || pocket || drive || boot);
  int last = rd(PH0), nc = 0, addr = 0, w = 0, d = 0, sync = 0, stall = 0,
      limit = drive ? 100000000 : pocket ? 2000000 : 10290865, fires = 0;
  int report = 0;
  for (int i = 0;; i++) {
    set(CLK2, isNodeHigh(cpu, 421));
    if (!last)
      address(addr, w);
    set(CLK0, !rd(CLK0));
    if (isNodeHigh(cpu, rdy) != isNodeHigh(s, 769))
      setNode(cpu, rdy, isNodeHigh(s, 769));
    int ph = rd(PH0);
    if (nc <= boot_end && ph != last) {
      step(cpu);
      if (!ph) {
        addr = readAddressBus(cpu);
        w = !readRW(cpu);
        sync = isNodeHigh(cpu, 539);
        if (w)
          assert((addr & 8191) == 0);
        memory[addr] = readByte(addr & 8191);
      }
    }
    if (nc <= boot_end && ph && !last && w) {
      assert((addr & 8191) == 0);
      writeNodes(s, 8, db, readDataBus(cpu));
    }
    if (nc == 100 + delay && i == 603 + 6 * delay) {
      setNode(cpu, res, 1);
      recalcNodeList(cpu);
    }
    if (!ph && last) {
      nc++;
      if (nc > boot_end + 1) {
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
              if (ref[j] != row[j] && !(j >= 4 && ticks < 3072)) {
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
#ifdef REPLAY_BENCH_TICKS
        // Only speed.sh builds a prefix run. It cannot certify a finish.
        if (line && ticks == REPLAY_BENCH_TICKS) {
          printf("stop %d %d %d %d %d %d %d %d\n", ticks, active, frame,
                 fires, ins, waits, addr, d);
          return 0;
        }
#endif
        if (ticks == limit)
          break;
      }
      if (nc > boot_end) {
        addr = readAddressBus(cpu);
        w = !readRW(cpu);
        sync = isNodeHigh(cpu, 539);
        if (drive && sync && !w && addr == 0xf016) {
          // Count real SYNCs, with WSYNC waits excluded. A row at TOP
          // describes RAM after the picture which has just been drawn.
          if (frame == 295 || frame >= final_frame - 130)
            printf("top %d %02x%02x%02x %d %d %d %d ins %d tick %d\n",
                   frame, ram[51], ram[53], ram[55], ram[82],
                   256 * ram[58] + ram[66], ram[84], ram[13], ins, ticks);
          if (line && frame == 295) {
            assert(!struck && ram[58] == 8 && ram[66] == 160);
            assert(!ram[82] && !ram[84] && !ram[13]);
            ram[58] ^= 64;
            struck++;
            printf("line %d tick %d distance %d\n", frame, ticks, 256 * ram[58] + ram[66]);
          }
          if (frame == final_frame)
            break;
        }
        if (upset && sync && !w && addr == 0xf016 && (frame == 295 || frame >= 502)) {
          printf("top %d tick %d ins %d active %d waits %d distance %d\n",
                 frame, ticks, ins, active, waits, 256 * ram[58] + ram[66]);
          if (frame == 295) {
            // At TOP, after the distance write and before VSYNC 296.
            // Change the cell without a bus cycle or a timer tick.
            assert(!struck && ticks == 6049942 && ins == 1516381);
            assert(ram[58] == 13 && ram[66] == 60 && !ram[82] && !ram[84]);
            ram[58] ^= 2;
            printf("upset %d tick %d distance %d\n", frame, ticks, 256 * ram[58] + ram[66]);
            struck++;
          } else if (frame == 504) {
            assert(ticks == 10211217 && ins == 2561202);
            assert(ram[58] == 97 && ram[66] == 104 && ram[82] == 1 && !ram[84]);
          }
        }
        if (pocket && sync && !w && addr == 0xfb00) {
          // First fetch of the diagnostic's report routine.
          assert(!report && !frame);
          FILE *result = fopen("report.ram", "wb");
          assert(result && fwrite(ram, 1, sizeof(ram), result) == sizeof(ram));
          assert(fclose(result) == 0);
          printf("report %d instructions %d ticks %d waits\n", ins, ticks, waits);
          report = 1;
        }
        // Transfer address after PHI2 has fallen.
        if (!w)
          memory[addr] = readByte(addr & 8191);
      }
    }
    if (nc > boot_end && ph && last && rd(CLK2) && !w &&
        ((addr & 8191) == 12 || (addr & 8191) == 13)) {
      int hi = rd(DB7_drvHi), lo = rd(DB7_drvLo);
      if (hi == lo) {
        fprintf(stderr, "bad trigger tick %d %d %d\n", ticks, hi, lo);
        return 4;
      }
      memory[addr] = 12 | (hi << 7);
      writeDataBus(cpu, memory[addr]);
      d = readDataBus(cpu);
      if (rd(CLK0))
        fires++;
    }
    if (ph && !last && nc > boot_end) {
      // The TIA drives the CPU hold and the high trigger bit.
      stall = !w && !isNodeHigh(cpu, rdy);
      step(cpu);
      d = readDataBus(cpu);
      ticks++;
      if (w) {
        assert(!stall);
        int a = addr & 8191;
        if (probe) {
          assert(a == stores && !d);
          int expected = (a > 2 ? first : 0) + (a > 66 ? 68 : 0);
          assert(waits == expected && ticks == 12 + 11 * a + expected);
          if (a == 67) {
            printf("phase %d waits %d %d\n", phase, first, waits - first);
            return 0;
          }
          stores++;
        }
        if ((a & 640) == 128) {
          int k = a & 127;
          if (!pocket && ((k == 13 && ram[k] == 1 && !d) || (k == 64 && !ram[k] && d) ||
              (k == 66 && !ram[k] && d) ||
              (k == 58 && ram[k] < 97 && d >= 97) || (k == 82 && !ram[k] && d)))
            printf("event %d %d %02x %02x %02x\n", frame, ticks, k + 128,
                   ram[k], d);
#if REPLAY_MIX
          mix_ram(k, ram[k], d);
#endif
          ram[k] = d;
        } else if (!(a & 128)) {
#if REPLAY_MIX
          mix_bus(a, d);
#endif
          if (upset && ticks >= 10199300 && ticks < 10199881 && (a % 64 == 27 || a % 64 == 28))
            printf("band %d %d\n", ticks, a % 64);
          writeNodes(s, 8, db, d);
          if (a % 64 == 0 && (d & 2)) {
            frame++;
            if (pocket) {
              assert(report);
              printf("page %d tick %d\n", frame, ticks);
            }
            if (frame >= 176)
              printf("frame %d tick %d clock %02x%02x%02x off %d distance %d "
                     "dq %d other %02x%02x%02x off %d distance %d dq %d\n",
                     frame, ticks, ram[51], ram[53], ram[55], ram[82],
                     256 * ram[58] + ram[66], ram[84], ram[52], ram[54],
                     ram[56], ram[83], 256 * ram[59] + ram[67], ram[85]);
            assert(frame <= final_frame);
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
    assert(isNodeHigh(cpu, 1171) == ph && isNodeHigh(cpu, 421) == ph);
    if (probe) {
      // At phase one horizontal clear masks the first WSYNC sample.
      int k = i - (857 + 6 * delay);
      if (k == 0) {
        assert(isNodeHigh(s, 406) == (phase < 2));
        assert(isNodeHigh(s, 332) == (phase >= 2));
      }
      if (k == 1 && phase < 2)
        assert(isNodeHigh(s, 332) == (phase == 1));
      if (0 <= k && k <= 6 * first + 4) {
        int clear = isNodeHigh(s, 2337) && isNodeHigh(s, 232);
        int pulse = isNodeHigh(s, 332);
        int latch = (prior_latch || pulse) && !clear;
        assert(isNodeHigh(s, 1482) == latch && isNodeHigh(s, 769) == !latch);
        if (k > 0 && k < 6 * first)
          assert(!clear);
        if (k == 6 * first)
          assert(clear);
        if (k >= 6 * first)
          assert(!pulse);
        if (k % 6 == 4)
          assert(isNodeHigh(cpu, rdy) == (k == 6 * first + 4));
      }
      prior_latch = isNodeHigh(s, 1482);
    }
    if (!probe && !pocket && !drive && (ticks >= 10249500 || ticks <= 5000)) {
      static FILE *nodes;
      if (!nodes)
        nodes = fopen("nodes.bin", "wb");
      FILE *sink = ticks <= 5000 ? boot : nodes;
      int row[] = {i, ticks, addr, w, stall, nc};
      fwrite(row, sizeof(row), 1, sink);
      for (int n = 0; n < 1725; n++)
        fputc(isNodeHigh(cpu, n), sink);
      for (int n = 0; n < 2660; n++)
        fputc(isNodeHigh(s, n), sink);
    }
    if (nc > boot_end + 1)
      assert(isNodeHigh(cpu, rdy) == isNodeHigh(s, 769));
    if (i == 652 + 6 * delay)
      assert(addr == (pocket ? 0xf800 : 0xf000));
    if (probe && i >= 7000)
      return 5;
    if (!pocket && !drive && i == 31000) {
      assert(fclose(boot) == 0);
      fprintf(stderr, "reset capture complete\n");
    }
#if REPLAY_MIX
    mix_sample();
#endif
    last = ph;
    if (nc > boot_end && rd(CLK0) && (pocket ? frame >= 1 : nc - boot_end >= 3550000)) {
      int color = rd(COLCNT_T0) + 2 * rd(COLCNT_T1) + 4 * rd(COLCNT_T2) +
                  8 * rd(COLCNT_T3);
      fputc((rd(BL_lowCtrl) << 7) | (color << 3) | lum(), output);
    }
  }
  if (pocket) {
    assert(report && frame >= 10);
    assert(!ferror(output) && fclose(output) == 0);
    return 0;
  }
#if REPLAY_MIX
  mix_report();
#endif
  printf("loads %d anchors %d minimum %d late_reads %d collisions %d\n", loads,
         anchors, min_gap, wraps, collisions);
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
  if (drive) {
    assert(frame == final_frame && struck == line && ticks < limit);
    assert(!ram[13] && !ram[84] && ram[82] == 1 && ram[58] == 97);
    return 0;
  }
  if (gold) {
    unsigned char row[] = {at,         at >> 8,     cart[at & 2047],
                           2,          readSP(cpu), readA(cpu),
                           readX(cpu), readY(cpu),  readP(cpu)};
    for (int i = 0; i < 9; ++i)
      assert(fgetc(gold) == row[i]);
    assert(fgetc(gold) == EOF && !ferror(gold));
  }
  if (upset) {
    assert(frame == 508 && struck == 1 && ins == 2581283);
    assert(active == 8225981 && waits == 2064884);
    assert(!ram[84] && ram[82] == 1 && ram[51] == 5 && ram[53] == 0x51 &&
           ram[55] == 0x10 && ram[58] == 97 && ram[66] == 104);
    return 0;
  }
  assert(frame == 508 && ins == 2581055 && active == 8225567 &&
         waits == 2065298);
  assert(!ram[84] && ram[82] == 1 && ram[51] == 5 && ram[53] == 0x57 &&
         ram[55] == 0x78 && ram[58] >= 97);
}
