// skip REC JSRCYCLE [-v] [-c N=V ...]: replay REC to the JSR that starts at JSRCYCLE, give it the stack-skip fault,
// then for each of the 64 settings of the six INPT lines run until the PC leaves TIA space and print where it went.
// -c sets a collision latch (the fast model does not compute them); default is CXP0FB = CXP1FB = $80.
#include "emu.h"
static int tia(u16 pc){ return !(pc&0x1000)&&!(pc&0x80); }
int main(int c,char**v){ load_rom("rom.a26"); load_rec(v[1]); u64 at=strtoull(v[2],0,10); int verbose=0,dump=-1; int cs[8]={0,0,0x80,0x80,0,0,0,0};
  for(int i=3;i<c;i++){ int n,x; if(!strcmp(v[i],"-v"))verbose=1; else if(!strcmp(v[i],"-k"))dump=strtol(v[++i],0,16); else if(!strcmp(v[i],"-c")&&sscanf(v[++i],"%d=%x",&n,&x)==2)cs[n&7]=x; }
  M m; boot(&m); cyc_hook=rec_hook; rec_hook(&m); while(m.cyc<at)step(&m); rec_hook(&m); cyc_hook=0;
  if(m.cyc!=at||rom[m.pc&0x7ff]!=0x20){printf("no JSR starts at cycle %llu (PC %04X)\n",(unsigned long long)at,m.pc);return 1;}
  for(int i=0;i<8;i++)m.coll[i]=cs[i]; m.jpend=1; m.js0=m.s; m.jold=m.ram[(m.s-1)&0x7f];
  while(m.pc&0x1000)step(&m);
  printf("left the cartridge at %04X, cycle %llu: A=%02X X=%02X Y=%02X S=%02X P=%02X INTIM=%02X bus=%02X\n",m.pc,(unsigned long long)m.cyc,m.a,m.x,m.y,m.s,m.p,m.intim,m.bus);
  for(int k=0;k<64;k++){ M t=m; for(int i=0;i<6;i++)t.line[i]=(k>>i)&1; drive_inpt(&t);
    char path[600]; int n=0,steps=0; path[0]=0;
    while(tia(t.pc)&&!t.jam&&steps<80){ if(verbose&&n<560)n+=snprintf(path+n,sizeof path-n,"%02X ",t.pc&0xff); step(&t); steps++; }
    if(dump==k){ printf("exp=%d ticks=%d div=%d pa7=%d bus=%02X swacnt=%02X swbcnt=%02X swcha_w=%02X swchb_w=%02X\n",t.expired,t.ticks,t.divider,t.pa7,t.bus,t.swacnt,t.swbcnt,t.swcha_w,t.swchb_w); for(int i=0;i<128;i++)printf("%02X%s",t.ram[i],i%16==15?"\n":" "); }
    printf("inpt %02x: exit %04X%s steps %2d undoc %d A=%02X X=%02X Y=%02X S=%02X P=%02X INTIM=%02X cyc+%llu %s\n",k,t.pc,t.jam?" JAM":"",steps,t.undoc,t.a,t.x,t.y,t.s,t.p,t.intim,(unsigned long long)(t.cyc-m.cyc),path); } }
