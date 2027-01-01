// ramlog REC CYCLES OUT PC: replays REC in the fast model and writes all 128 bytes of RAM each time the instruction at PC
// starts, except the first (the entry), and prints how the joystick lines move after the entry.
#include "emu.h"
int main(int c,char**v){ if(c<5)return 2; load_rom("rom.a26"); load_rec(v[1]); u64 end=strtoull(v[2],0,10),first=0; u16 pc=strtoul(v[4],0,16); FILE*o=fopen(v[3],"wb");
  M m; boot(&m); cyc_hook=rec_hook; rec_hook(&m); m.coll[2]=m.coll[3]=0;
  while(m.cyc<end&&!m.jam){ if(m.cyc>178802&&!m.coll[2]&&!first)m.coll[2]=m.coll[3]=0x80; if(m.rdy&&m.pc==pc){ if(!first)first=m.cyc; else fwrite(m.ram,1,128,o); } step(&m); }
  fclose(o); u64 n=0,gap=~0ull,last=0; for(u32 i=0;i<nev;i++)if(evs[i].cycle>first){ n++; if(last&&evs[i].cycle-last<gap)gap=evs[i].cycle-last; last=evs[i].cycle; }
  printf("first field starts at cycle %llu; %llu line changes after it, least spacing %llu cycles (%.2f ms)%s\n",(unsigned long long)first,(unsigned long long)n,(unsigned long long)(n>1?gap:0),n>1?gap/1193.182:0.0,m.jam?" JAM":""); return 0; }
