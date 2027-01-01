// t53 ROM STARTPC JSRPC < snapshot: the transistor-level 6502 (perfect6502) runs the cartridge from STARTPC,
// with the registers and RAM of the snapshot (emu/snap.c), to the end of the JSR at JSRPC, twice: as the
// switch model has it, and with one rule changed once during that JSR: the first time nodes 54 (SB0) and 1167
// (ALUA0) are joined with no path to power or ground and only their charge to share, both read low.
// Prints every write of the JSR and the stack pointer after it.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "types.h"
#include "netlist_sim.h"
#include "perfect6502.h"
extern int t53_low, t53_hits;   // in perfect6502's netlist_sim.c with the one rule made switchable (check/t53.sh)
enum { clk0 = 1171 };
static unsigned char rom[2048], ram0[128];
static FILE*dump;
static int run(int low, int a, int x, int y, int s, int p, int start, int jsr, int report[8]){
  for(int i=0;i<65536;i++)memory[i]=(i&0x1000)?rom[i&0x7ff]:0;
  for(int i=0;i<128;i++)memory[0x80+i]=memory[0x180+i]=ram0[i];
  unsigned char stub[]={0xA2,s,0x9A,0xA9,p,0x48,0xA9,a,0xA2,x,0xA0,y,0x28,0x4C,start&255,start>>8};   // S, then P through the stack
  memcpy(memory+0x0400,stub,sizeof stub); memory[0x100+s]=ram0[s&0x7f]; memory[0xFFFC]=0x00; memory[0xFFFD]=0x04;
  void*st=initAndResetChip(); t53_low=t53_hits=0; int in=0,n=0,done=0,half=0;
  for(int i=0;i<4000&&!done;i++){
    int before=t53_hits; step(st);
    if(in&&low&&dump){ fprintf(dump,"%d ",t53_hits-before); for(int k=0;k<1725;k++)fputc('0'+!!isNodeHigh(st,k),dump); fputc('\n',dump); }   // every node after each half cycle of the JSR, for die.py
    if(t53_hits&&!getenv("T53_EVERY"))t53_low=0;        // once, as in the experiment; T53_EVERY=1 applies it each time the pair floats
    if(!isNodeHigh(st,clk0))continue;              // after the high half: the bus is settled and a write has been done
    int ab=readAddressBus(st),sync=isNodeHigh(st,1156)&&isNodeHigh(st,539);
    if(!in&&sync&&ab==jsr){in=1;half=0;t53_low=low;}
    else if(in){ half++;
      if(!readRW(st)){ report[n++]=ab; report[n++]=memory[ab]; }
      if(sync){ done=1; t53_low=0; report[6]=readSP(st); report[7]=ab; } } }
  if(!done){fprintf(stderr,"the JSR at %04X was not reached\n",jsr);exit(1);}
  printf("  %s: writes $%04X=$%02X, $%04X=$%02X; stack pointer $%02X; next fetch $%04X; rule applied %d time(s)%s\n",low?"pair low ":"switch model",report[0],report[1],report[2],report[3],report[6],report[7],t53_hits,"");
  return t53_hits; }
int main(int c,char**v){ FILE*f=fopen(v[1],"rb"); if(!f||fread(rom,1,2048,f)!=2048)return 2; int start=strtol(v[2],0,16),jsr=strtol(v[3],0,16);
  unsigned a,x,y,s,p,pc,old; if(scanf("%x %x %x %x %x",&a,&x,&y,&s,&p)!=5)return 2; for(int i=0;i<128;i++){unsigned b; if(scanf("%2x",&b)!=1)return 2; ram0[i]=b;} if(scanf("%x %x",&pc,&old)!=2)return 2;
  int n[8]={0},l[8]={0}; printf("JSR at $%04X, S=$%02X, old byte in the slot below the high byte: $%02X\n",jsr,s,old);
  if(getenv("T53_DUMP"))dump=fopen(getenv("T53_DUMP"),"w");
  run(0,a,x,y,s,p,start,jsr,n); int hits=run(1,a,x,y,s,p,start,jsr,l);
  int lo=(jsr+2)&255, ok = n[0]==0x100+s&&n[2]==0x100+((s-1)&255)&&n[6]==((s-2)&255) && l[0]==n[0]&&l[1]==n[1] && l[2]==0x100+((s-2)&255)&&l[3]==lo&&l[6]==((s-3)&255) && l[7]==n[7] && hits>=1;
  printf("  %s\n",ok?"SAME OUTCOME as the experiment: high byte in place, low byte one slot lower, the slot between untouched, S one lower, same subroutine entered":"DIFFERENT from the experiment"); return !ok; }
