// win REC JSRCYCLE INPT PASS...: a workbench for the loader. Replays REC to the JSR at JSRCYCLE, gives it the
// stack-skip fault, holds the six INPT lines at INPT (hex) through the slide, and then feeds each PASS to the
// RIOT window: "J/W" or "J=D/W", where J is the byte on the joystick lines when SWCHA is fetched as an opcode,
// D the byte for a second read of SWCHA in the same pass, and W the console switches (SWCHB) as the next opcode.
// Prints every instruction and the state after each pass.
#include "emu.h"
static int jv,dv,nread; static void hook(M*m,int reg){ if(reg==0){ m->mux=nread++?dv:jv; } }
int main(int c,char**v){ load_rom("rom.a26"); load_rec(v[1]); u64 at=strtoull(v[2],0,10); int k=strtol(v[3],0,16);
  M m; boot(&m); cyc_hook=rec_hook; rec_hook(&m); while(m.cyc<at)step(&m); rec_hook(&m); cyc_hook=0;
  m.coll[2]=m.coll[3]=0x80; m.jpend=1; m.js0=m.s; m.jold=m.ram[(m.s-1)&0x7f];
  while(m.pc&0x1000)step(&m); for(int i=0;i<6;i++)m.line[i]=(k>>i)&1; drive_inpt(&m);
  while(!(m.pc&0x1000)&&!(m.pc&0x80)&&!m.jam)step(&m);
  printf("arrive %04X cycle %llu A=%02X X=%02X Y=%02X S=%02X P=%02X INTIM=%02X exp=%d\n",m.pc,(unsigned long long)m.cyc,m.a,m.x,m.y,m.s,m.p,m.intim,m.expired);
  for(int i=0;i<128;i++)printf("%02X%s",m.ram[i],i%16==15?"\n":" ");
  port_hook=hook;
  for(int i=4;i<c;i++){ unsigned j,d=0xff,w;
    if(v[i][0]=='S'){ int kk=strtol(v[i]+1,0,16); for(int q=0;q<6;q++)m.line[q]=(kk>>q)&1; drive_inpt(&m); printf("slide");
      for(int q=0;q<80&&!(m.pc&0x1000)&&!(m.pc&0x80)&&!m.jam;q++){ printf(" %04X",m.pc); step(&m);} printf("\n   -> PC=%04X A=%02X X=%02X Y=%02X P=%02X S=%02X\n",m.pc,m.a,m.x,m.y,m.p,m.s); if(m.jam||(m.pc&0x1000))break; continue; }
    if(sscanf(v[i],"%x=%x/%x",&j,&d,&w)!=3){ d=0xff; if(sscanf(v[i],"%x/%x",&j,&w)!=2){printf("bad pass %s\n",v[i]);return 1;} }
    jv=j; dv=d; nread=0; m.swchb_raw=0x34|(w&0xcb); u64 c0=m.cyc; printf("pass %-8s",v[i]);
    do{ u16 pc=m.pc; printf(" %02X:",pc&0xff); u64 cc=m.cyc; step(&m); printf("%llu",(unsigned long long)(m.cyc-cc)); }
    while(!m.jam&&!(m.pc&0x1000)&&(m.pc&0x280)==0x280&&(m.pc&7)!=0);
    printf("\n   -> PC=%04X +%llu A=%02X X=%02X Y=%02X P=%02X(%s%s%s%s) INTIM=%02X exp=%d | $82=%02X $CC=%02X $CD=%02X $F0=%02X | swcha_w=%02X ddra=%02X swchb_w=%02X ddrb=%02X%s\n",m.pc,(unsigned long long)(m.cyc-c0),m.a,m.x,m.y,m.p,m.p&0x80?"N":"",m.p&0x40?"V":"",m.p&2?"Z":"",m.p&1?"C":"",m.intim,m.expired,m.ram[2],m.ram[0x4c],m.ram[0x4d],m.ram[0x70],m.swcha_w,m.swacnt,m.swchb_w,m.swbcnt,m.jam?" JAM":"");
    if(m.jam||(m.pc&0x1000)){printf("left the window\n");break;} } }
