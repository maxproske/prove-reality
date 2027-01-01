// jsrs REC [COUNT]: list every JSR executed: cycle of its first cycle, address, S and the byte in the slot
// below the one its low byte goes to (what the t53 fault leaves as the return's high byte).
#include "emu.h"
int main(int c,char**v){ load_rom("rom.a26"); load_rec(v[1]); int n=c>2?atoi(v[2]):20; u64 from=c>3?strtoull(v[3],0,10):0;
  M m; boot(&m); cyc_hook=rec_hook; rec_hook(&m);
  while(n>0&&!m.jam){ if(m.rdy&&(m.pc&0x1000)&&rom[m.pc&0x7ff]==0x20&&m.cyc>=from){ n--; u8 old=m.ram[(m.s-1)&0x7f]; u16 land=((old<<8)|((m.pc+2)&0xff))+1;
      printf("cycle %llu JSR at %04X S=%02X old[S-1]=%02X fault would return to %04X (%s)\n",(unsigned long long)m.cyc,m.pc,m.s,old,land,(land&0x1000)?"cartridge":(land&0x80)?((land&0x200)?"RIOT":"RAM"):"TIA"); }
    step(&m); } }
