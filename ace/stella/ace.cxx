// The replayer for Stella: the same recordings and the same trace as gopher/main.go, on Stella's emulation core.
//   build/sref -rec FILE -cycles N [-trace OUT.txt] [-from C] [-to C] [-code code778.txt] [-noflip]
//              [-frames OUT.txt] [-video OUT.gray [-video-top T] [-video-lines N]]
// -frames: one line per television frame, as gopher/main.go writes it (number, cycle it was seen complete, scanlines).
// -rgb in place of -video: the same in colour, three bytes a pixel. -video-from C: only frames complete after cycle C.
// -video: every frame as Stella's TIA drew it, 160 x N bytes of brightness (the darkest of a hue is not black), from line T of its picture area.
// The port lines are read from the recording at the cycle of each read (hooks patched into Stella's RIOT and
// TIA by stella/build.sh). A J line is the transistor fault at a JSR, an X line one RAM bit flip.
#include "palette.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include "bspf.hxx"
#include "StellaLIBRETRO.hxx"
#include "OSystemLIBRETRO.hxx"
#include "Console.hxx"
#include "System.hxx"
#include "M6502.hxx"
#include "M6532.hxx"
#include "TIA.hxx"

struct Ev { char kind; unsigned long long cycle; unsigned v; int bit; };
static std::vector<Ev> evs; static size_t evi;
static System* sys; static long long off;       // recording cycle = Stella cycle + off
static uInt8 mux = 0xff, swb = 0x37; static int line[6] = {0,0,0,0,1,1};
static int jpend; static uInt8 js0, jold; static int faults; static bool noflip;
struct Ace {
  static uInt8& sp(M6502& c) { return c.SP; } static uInt16 pc(M6502& c) { return c.PC; }
  static uInt8 a(M6502& c) { return c.A; } static uInt8 x(M6502& c) { return c.X; } static uInt8 y(M6502& c) { return c.Y; }
  static uInt8 p(M6502& c) { return c.PS(); } static void sei(M6502& c) { c.I = true; } static bool halted(M6502& c) { return c.myHaltRequested; } static void halt(M6502& c) { c.aceHalt(); }
  static uInt8* ram(M6532& r) { return r.myRAM.data(); } static uInt8 timer(M6532& r) {   // INTIM now, without disturbing the RIOT's own bookkeeping
    auto t = r.myTimer; auto s = r.mySubTimer; auto w = r.myWrappedThisCycle; auto l = r.myLastCycle; auto f = r.myInterruptFlag;
    r.updateEmulation(); uInt8 v = r.myTimer;
    r.myTimer = t; r.mySubTimer = s; r.myWrappedThisCycle = w; r.myLastCycle = l; r.myInterruptFlag = f;
    return v; }
};
static void due(unsigned long long done) {      // apply every line whose cycle has completed
  while (evi < evs.size() && evs[evi].cycle <= done) { const Ev& e = evs[evi++];
    switch (e.kind) {
      case 'A': mux = e.v; break;
      case 'B': swb = 0x34 | (e.v & 0xcb); break;
      case 'F': for (int i = 0; i < 6; i++) line[i] = (e.v >> i) & 1; break;
      case 'X': if (noflip) break; Ace::ram(sys->m6532())[e.v & 127] ^= 1 << e.bit; faults++; break;
      case 'J': if (noflip) break; jpend = 1; js0 = Ace::sp(sys->m6502()); jold = Ace::ram(sys->m6532())[(js0 - 1) & 127]; faults++; break;
    } } }
// a read happens during the cycle Stella has just counted
bool ace_on = false;
static void now() { due(sys->cycles() - 1 + off); }
uInt8 ace_swcha() { now(); return mux; }
uInt8 ace_swchb() { now(); return swb; }
bool ace_inpt(int i) { now(); return line[i]; }

int main(int argc, char** argv) {
  const char *rec = 0, *trace = 0, *codef = 0, *romn = "rom.a26", *framesn = 0, *videon = 0; int vlines = 192, vtop = 0; bool rgb = false; unsigned long long vfrom = 0; unsigned long long cycles = 0, from = 0, to = ~0ull;
  for (int i = 1; i < argc; i++) { std::string a = argv[i];
    if (a == "-rec") rec = argv[++i]; else if (a == "-trace") trace = argv[++i]; else if (a == "-code") codef = argv[++i];
    else if (a == "-cycles") cycles = strtoull(argv[++i], 0, 10); else if (a == "-from") from = strtoull(argv[++i], 0, 10);
    else if (a == "-to") to = strtoull(argv[++i], 0, 10); else if (a == "-noflip") noflip = true; else if (a == "-frames") framesn = argv[++i]; else if (a == "-video") videon = argv[++i]; else if (a == "-rgb") { videon = argv[++i]; rgb = true; } else if (a == "-video-from") vfrom = strtoull(argv[++i], 0, 10); else if (a == "-video-lines") vlines = atoi(argv[++i]); else if (a == "-video-top") vtop = atoi(argv[++i]); else if (a == "-rom") romn = argv[++i]; else { fprintf(stderr, "unknown %s\n", argv[i]); return 2; } }
  if (rec) { FILE* f = fopen(rec, "r"); char ln[256]; if (!f) return 2;
    while (fgets(ln, sizeof ln, f)) { Ev e{}; if (sscanf(ln, " %c %llu %x %d", &e.kind, &e.cycle, &e.v, &e.bit) >= 3) evs.push_back(e); } fclose(f); }
  std::vector<char> code(65536, 0); if (codef) { FILE* f = fopen(codef, "r"); unsigned a; while (f && fscanf(f, "%x", &a) == 1) code[a] = 1; if (f) fclose(f); }
  FILE* rf = fopen(romn, "rb"); static uInt8 rom[2048]; if (!rf || fread(rom, 1, 2048, rf) != 2048) return 2; fclose(rf);
  StellaLIBRETRO st; st.setROM(romn, rom, 2048);
  if (!st.create(false)) { fprintf(stderr, "Stella did not start\n"); return 2; }
  sys = &st.osystem().console().system(); M6502& cpu = sys->m6502(); M6532& riot = sys->m6532();
  off = -(long long)sys->cycles();             // both replayers count from the first instruction
  ace_on = true; Ace::sei(cpu);                // a 6507 comes out of reset with interrupts masked; Stella's core leaves the flag clear
  TIA& tia = st.osystem().console().tia(); FILE* ff = framesn ? fopen(framesn, "w") : 0; FILE* vf = videon ? fopen(videon, "wb") : 0; uInt32 seen = 0;
  std::vector<uInt8> row(160 * vlines);
  FILE* tf = trace ? fopen(trace, "w") : 0; bool outside = false; unsigned long long n = 0;
  for (;;) {
    if (Ace::halted(cpu)) Ace::halt(cpu);       // WSYNC: the next instruction starts when the line ends
    unsigned long long cyc = sys->cycles() + off; if (cycles && cyc >= cycles) break;
    due(cyc);
    if (jpend == 1) jpend = 2;                  // the JSR runs first
    else if (jpend == 2) { jpend = 0; uInt8* ram = Ace::ram(riot); uInt8 lo = ram[(js0 - 1) & 127]; ram[(js0 - 1) & 127] = jold; ram[(js0 - 2) & 127] = lo; Ace::sp(cpu) = js0 - 3; }
    uInt16 pc = Ace::pc(cpu);
    if (tf && cyc >= from && cyc <= to) { uInt32 h = 2166136261u; const uInt8* ram = Ace::ram(riot); for (int i = 0; i < 128; i++) { h ^= ram[i]; h *= 16777619u; }
      fprintf(tf, "%llu %04X a%02X x%02X y%02X s%02X p%02X t%02X b%02X r%08X\n", cyc, pc, Ace::a(cpu), Ace::x(cpu), Ace::y(cpu), Ace::sp(cpu), Ace::p(cpu) & 0xcf, Ace::timer(riot), sys->getDataBusState(), h); }
    if (codef && !outside && !code[pc]) { outside = true; printf("first instruction outside the cartridge's code: PC=%04X at cycle %llu (faults so far: %d)\n", pc, cyc, faults); }
    cpu.execute(1); n++;
    if ((ff || vf) && tia.newFramePending()) { seen++;
      if (ff) fprintf(ff, "%u %llu %u\n", seen, (unsigned long long)(sys->cycles() + off), tia.scanlinesLastFrame());
      tia.renderToFrameBuffer();
      if (vf && sys->cycles() + off >= vfrom && rgb) { const uInt8* fb = tia.frameBuffer() + 160 * vtop; std::vector<uInt8> c(3 * row.size()); for (size_t i = 0; i < row.size(); i++) memcpy(&c[3 * i], PAL[fb[i] >> 1], 3); fwrite(c.data(), 1, c.size(), vf); }
      else if (vf && sys->cycles() + off >= vfrom) { const uInt8* fb = tia.frameBuffer() + 160 * vtop; for (size_t i = 0; i < row.size(); i++) { int l = (fb[i] >> 1) & 7; row[i] = l ? l * 36 : fb[i] >> 4 ? 18 : 0; } fwrite(row.data(), 1, row.size(), vf); } }
  }
  if (tf) fclose(tf); if (ff) fclose(ff); if (vf) fclose(vf);
  if (codef && !outside) printf("every instruction started inside the cartridge's code\n");
  printf("end: cycle %llu PC=%04X A=%02X X=%02X Y=%02X S=%02X INTIM=%02X instructions %llu\n", (unsigned long long)(sys->cycles() + off), Ace::pc(cpu), Ace::a(cpu), Ace::x(cpu), Ace::y(cpu), Ace::sp(cpu), Ace::timer(riot), n);
  return 0; }
