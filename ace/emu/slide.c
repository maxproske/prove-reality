// slide REC CYCLE [ADDR BIT]: replay REC to CYCLE (an instruction start), flip a RAM bit (default $FF bit 4),
// then for each of the 64 settings of the six INPT lines run until the PC leaves TIA space and print where it went.
#include "emu.h"
static int tia(u16 pc){ return !(pc&0x1000)&&!(pc&0x80); }
int main(int c,char**v){ load_rom("rom.a26"); load_rec(v[1]); u64 at=strtoull(v[2],0,10); int addr=c>3?strtol(v[3],0,16):0xff,bit=c>4?atoi(v[4]):4; int verbose=0; int pk[64][2],npk=0; for(int i=5;i<c;i++){ if(!strcmp(v[i],"-v"))verbose=1; else if(sscanf(v[i],"%x=%x",&pk[npk][0],&pk[npk][1])==2)npk++; }
  M m; boot(&m); cyc_hook=rec_hook; rec_hook(&m); while(m.cyc<at)step(&m); rec_hook(&m); cyc_hook=0;
  if(m.cyc!=at){printf("cycle %llu is not an instruction start\n",(unsigned long long)at);return 1;}
  m.coll[2]=m.coll[3]=0x80; for(int i=0;i<npk;i++)m.ram[pk[i][0]&127]=pk[i][1]; m.ram[addr&127]^=1<<bit;
  for(int k=0;k<64;k++){ M t=m; for(int i=0;i<6;i++)t.line[i]=(k>>i)&1; drive_inpt(&t);
    step(&t); char path[400]; int n=0,steps=0; path[0]=0;
    while(tia(t.pc)&&!t.jam&&steps<80){ if(verbose)n+=snprintf(path+n,sizeof path-n>0?sizeof path-n:0,"%02X ",t.pc&0xff); step(&t); steps++; }
    u16 p1=t.pc; int jm=0; if(!t.jam&&(p1&0x1fff)==0x0181){ step(&t); jm=1; }
    printf("inpt %02x: exit %04X%s steps %2d undoc %d -> %04X A=%02X X=%02X Y=%02X S=%02X P=%02X INTIM=%02X exp=%d cyc+%llu %s\n",k,p1,t.jam?" JAM":"",steps,t.undoc,jm?t.pc:0,t.a,t.x,t.y,t.s,t.p,t.intim,t.expired,(unsigned long long)(t.cyc-at),path); } }
