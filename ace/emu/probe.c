// probe REC FROMCYCLE PC [COUNT]: list the cycles at which an instruction starts at PC, with registers and RAM.
#include "emu.h"
int main(int c,char**v){ load_rom("rom.a26"); load_rec(v[1]); u64 from=strtoull(v[2],0,10); u16 pc=strtoul(v[3],0,16); int n=c>4?atoi(v[4]):4;
  M m; boot(&m); cyc_hook=rec_hook; rec_hook(&m);
  while(n>0&&m.cyc<from+40000000){ if(m.rdy&&m.pc==pc&&m.cyc>=from){ n--; printf("cycle %llu A=%02X X=%02X Y=%02X S=%02X P=%02X INTIM=%02X exp=%d ticks=%d bus=%02X\n",(unsigned long long)m.cyc,m.a,m.x,m.y,m.s,m.p,m.intim,m.expired,m.ticks,m.bus);
      for(int i=0;i<128;i++)printf("%02X%s",m.ram[i],i%16==15?"\n":" "); } step(&m); } }
