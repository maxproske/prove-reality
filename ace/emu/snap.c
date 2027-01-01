// snap REC JSRCYCLE STARTPC: the registers and RAM the last time an instruction started at STARTPC before the
// JSR at JSRCYCLE, as one line "A X Y S P" and 128 RAM bytes in hex, then the byte in the slot the fault skips.
#include "emu.h"
int main(int c,char**v){ load_rom("rom.a26"); load_rec(v[1]); u64 at=strtoull(v[2],0,10); u16 sp=strtol(v[3],0,16);
  M m,s; boot(&m); cyc_hook=rec_hook; rec_hook(&m); s=m; while(m.cyc<at){ if(m.rdy&&m.pc==sp)s=m; step(&m); }
  if(rom[m.pc&0x7ff]!=0x20){fprintf(stderr,"no JSR starts at cycle %llu\n",(unsigned long long)at);return 1;}
  printf("%02X %02X %02X %02X %02X\n",s.a,s.x,s.y,s.s,s.p); for(int i=0;i<128;i++)printf("%02X",s.ram[i]); printf("\n%04X %02X\n",m.pc,m.ram[(m.s-1)&0x7f]); }
