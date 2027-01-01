// sound REC CYCLES FROM: replays REC in the fast model and prints the six sound registers (AUDC0 AUDF0 AUDV0 AUDC1 AUDF1
// AUDV1) each time the program turns the vertical sync on after cycle FROM; the last line is the trace hash's twin, a count.
#include "emu.h"
static u8 reg[64],on; static u64 from,fields;
static void hook(M*m,int r,u8 v){ if(m->cyc<from)return; reg[r]=v;
  if(r==0){ if((v&2)&&!on){ printf("%d %d %d %d %d %d\n",reg[0x15]&15,reg[0x17]&31,reg[0x19]&15,reg[0x16]&15,reg[0x18]&31,reg[0x1a]&15); fields++; } on=v&2; } }
int main(int c,char**v){ if(c<4)return 2; load_rom("rom.a26"); load_rec(v[1]); u64 end=strtoull(v[2],0,10); from=strtoull(v[3],0,10);
  M m; boot(&m); cyc_hook=rec_hook; rec_hook(&m); tia_hook=hook; m.coll[2]=m.coll[3]=0;
  while(m.cyc<end&&!m.jam){ if(m.cyc>178802&&!m.coll[2]&&m.cyc<from)m.coll[2]=m.coll[3]=0x80; step(&m); }
  fprintf(stderr,"%llu fields%s\n",(unsigned long long)fields,m.jam?" JAM":""); return 0; }
