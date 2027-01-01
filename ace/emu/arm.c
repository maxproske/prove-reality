// arm RF F P2GEAR OUT.rec: the plain arming race. Black-and-white switch, both difficulty switches B.
// Player 1 holds the stick left from power-on (gear byte $80). Player 2 shifts up to P2GEAR after the
// countdown. Reset is pressed for frame RF. Prints the RAM at every RTS of frame F with $F1 $66 on the stack.
#include "emu.h"
int main(int c,char**v){ load_rom("rom.a26"); int rf=atoi(v[1]),F=atoi(v[2]),g2=atoi(v[3]); FILE*o=fopen(v[4],"w"); int gas=c>5?atoi(v[5]):0; u8 fi=0x30;
  M m; boot(&m); int f=0; u8 a=0xff,b=0x37; fprintf(o,"A 0 ff\nF 0 30\nB 0 37\n"); m.mux=a; m.swchb_raw=b;
  while(f<=F){ if(m.rdy&&m.pc==0xF016){ f++; if(f>F)break; int t=f-rf-165; u8 na=0xbf, nb=f==rf?0x36:0x37;
      if(t>=0&&t<10*g2&&t%10<5)na&=~4;
      u8 nf=(gas&&f>=F-gas)?0x10:0x30; if(nf!=fi){fprintf(o,"F %llu %02x\n",(unsigned long long)m.cyc,fi=nf); for(int i=0;i<6;i++)m.line[i]=(fi>>i)&1; drive_inpt(&m);}
      if(na!=a)fprintf(o,"A %llu %02x\n",(unsigned long long)m.cyc,a=na); if(nb!=b)fprintf(o,"B %llu %02x\n",(unsigned long long)m.cyc,b=nb);
      m.mux=a; m.swchb_raw=b; }
    if(f==F&&m.rdy&&m.pc==0xF52C&&m.ram[0x7f]==0xf1&&m.ram[0x7e]==0x66){ printf("RTS cycle %llu A=%02X X=%02X Y=%02X S=%02X P=%02X INTIM=%02X exp=%d ticks=%d div=%d line %llu\n",(unsigned long long)m.cyc,m.a,m.x,m.y,m.s,m.p,m.intim,m.expired,m.ticks,m.divider,(unsigned long long)((m.cyc-m.phase)%76));
      for(int i=0;i<128;i++)printf("%02X%s",m.ram[i],i%16==15?"\n":" "); }
    step(&m); }
  fclose(o); }
