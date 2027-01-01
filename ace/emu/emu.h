// Fast model of the Atari 2600 for searching. It copies Gopher2600 (commit b0ed48a) access for
// access: hardware/cpu/cpu.go, hardware/riot/timer/timer.go, hardware/riot/ports/ports.go and
// hardware/memory. The TIA is reduced to what the CPU can read back: sixteen read registers, the
// WSYNC halt and the fire-button latch. Collision latches are not computed; set_coll() supplies them.
// Agreement with Gopher2600 is checked by comparing instruction traces, never assumed.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include "ops.h"
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32; typedef uint64_t u64;
enum{FC=1,FZ=2,FI=4,FD=8,FV=64,FN=128};
#define WSYNC_PHASE 0 /* RDY is released at the end of every cycle n with n % 76 == WSYNC_PHASE */
static u8 rom[2048];
typedef struct {
  u8 ram[128]; u8 a,x,y,s,p; u16 pc; u8 bus; u64 cyc;
  u8 intim,expired,pa7; int ticks,divider;                 // RIOT timer
  u8 wrapped;                                              // Stella's rule only: the timer passed $FF in this cycle
  u8 mux,swcha_w,swacnt,swchb_raw,swchb_w,swbcnt;          // RIOT ports
  u8 coll[8],line[6],inpt[6],latch;                        // TIA read side
  u8 rdy,jam,rsync,undoc; int phase;
  u32 evi;                                                 // next line of the recording
  u8 jpend,jold,js0;                                       // the stack-skip fault of a J line, waiting for its JSR to finish
} M;
static void (*cyc_hook)(M*)=0;   // called before every cycle; m->cyc cycles have completed
static void (*port_hook)(M*,int)=0; // called before the CPU reads SWCHA (0), SWCHB (2) or INPTn (8+n); it may set the lines
static void (*tia_hook)(M*,int,u8)=0;  // called on every CPU write to the TIA, with the register and the byte
static void drive_inpt(M*m){ for(int i=0;i<6;i++){ u8 d=m->line[i]?0x80:0; if(i>=4&&d==0x80&&m->latch)continue; m->inpt[i]=d; } }
static void timer_step(M*m,int sig){
  u8 intim=m->intim;
  if(sig==1){ if(m->ticks!=0||intim!=0xff)m->expired=0; }
  else if(sig==2) m->pa7=0;
  m->ticks--;
  if(m->ticks<=0){ intim--; if(intim==0xff)m->expired=1; m->intim=intim; m->ticks=m->expired?0:m->divider; } }
// RIOT=stella in the environment swaps the timer for Stella 7.0c's (emucore/M6532.cxx). The two agree until the program
// reads INTIM after an underflow: Gopher2600 then counts once more and restarts the prescaler, Stella holds the value and
// keeps the prescaler's phase. In that mode ticks is Stella's mySubTimer, and the timer moves before each access.
static int riot_stella=0;
static void begin_cycle(M*m){
  if(!riot_stella)return;
  int old=m->ticks, c=1; m->wrapped=0; m->ticks=(old+1)%m->divider;
  if(!m->expired){ if((1+old)/m->divider>m->intim){ c=0; m->wrapped=1; m->intim=0xff; m->expired=1; } else { m->intim-=(1+old)/m->divider; c=0; } }
  if(m->expired){ m->intim-=c; m->wrapped=m->intim==0xff; } }
static void end_cycle(M*m,int sig){ if(riot_stella){ if(sig==2)m->pa7=0; } else timer_step(m,sig); m->cyc++; if(m->cyc%76==(u64)m->phase)m->rdy=1; }
static u8 rd(M*m,u16 a){
  if(cyc_hook)cyc_hook(m);
  begin_cycle(m);
  u8 v; int sig=0;
  if(a&0x1000) v=rom[a&2047];
  else if((a&0x280)==0x280){
    if(a&4){ if(a&1){v=(m->expired?0x80:0)|(m->pa7?0x40:0);sig=2;} else {v=m->intim;sig=1; if(riot_stella&&!m->wrapped)m->expired=0;} }
    else { if(port_hook&&!(a&1))port_hook(m,a&3); switch(a&3){ case 0:v=m->mux&(m->swcha_w|~m->swacnt);break; case 1:v=m->swacnt;break;
      case 2:v=(~m->swbcnt&m->swchb_raw)|(m->swchb_w&m->swbcnt);break; default:v=m->swbcnt; } } }
  else if(a&0x80) v=m->ram[a&127];
  else { int r=a&15; if(port_hook&&r>=8&&r<14)port_hook(m,r); v=(r<8?m->coll[r]:r<14?m->inpt[r-8]:0)|(m->bus&0x3f); }
  m->bus=v; end_cycle(m,sig); return v; }
static void wr(M*m,u16 a,u8 v){
  if(cyc_hook)cyc_hook(m);
  begin_cycle(m);
  m->bus=v; int wsync=0;
  if(a&0x1000){}
  else if((a&0x280)==0x280){ int r=a&0x17;
    if(r>=0x14){ static const int dv[4]={1,8,64,1024}; m->divider=dv[r&3];
      if(riot_stella){ m->intim=v; m->ticks=m->divider-1; if(!m->wrapped)m->expired=0; }
      else { m->expired=(m->ticks==0&&m->intim==0xff); m->ticks=0; m->intim=v; } }
    else if(r<4) switch(r){ case 0:m->swcha_w=v;break; case 1:m->swacnt=v;break; case 2:m->swchb_w=v;break; default:m->swbcnt=v; } }
  else if(a&0x80) m->ram[a&127]=v;
  else { if(tia_hook)tia_hook(m,a&0x3f,v);
    switch(a&0x3f){ case 1:m->latch=(v&0x40)!=0; drive_inpt(m); break; case 2:wsync=1;break; case 3:m->rsync++; m->phase=(m->cyc+2)%76; break; case 0x2c:memset(m->coll,0,8);break; } }
  end_cycle(m,0); if(wsync)m->rdy=0; }
static u16 rd16(M*m,u16 a){ u8 l=rd(m,a); u8 h=rd(m,(a&0xff00)|((a+1)&0xff)); return h<<8|l; }
static void fl(M*m,int f,int on){ if(on)m->p|=f; else m->p&=~f; }
static void nz(M*m,u8 v){ m->p=(m->p&~(FN|FZ))|(v&0x80)|(v?0:FZ); }
static u8 add(M*m,u8 r,u8 val,int carry,int*rc,int*ov){ u8 v=r; r+=val; if(carry)r++; *ov=((v^r)&(val^r)&0x80)!=0; *rc=(v==r)?carry:(r<v); return r; }
static void adc(M*m,u8 val){ int c=m->p&FC,rc,ov;
  if(m->p&FD){ u8 r=m->a; u8 br=add(m,r,val,c,&rc,&ov); int rzero=br==0;
    u8 al=(r&0x0f)+(val&0x0f); if(c)al++; if(al>=0x0a)al=((al+6)&0x0f)+0x10;
    u16 a1=(u16)(r&0xf0)+(u16)(val&0xf0)+al; if(a1>=0xa0)a1+=0x60; rc=a1>=0x100;
    int16_t a2=(int16_t)(r&0xf0)+(int16_t)(val&0xf0)+(int16_t)al; int rs=(a2&0x80)==0x80; ov=((r^(u8)a2)&(val^(u8)a2)&0x80)!=0;
    m->a=(u8)a1; fl(m,FC,rc);fl(m,FZ,rzero);fl(m,FV,ov);fl(m,FN,rs); }
  else { m->a=add(m,m->a,val,c,&rc,&ov); fl(m,FC,rc);fl(m,FV,ov);nz(m,m->a); } }
static void sbc(M*m,u8 val){ int c=m->p&FC,rc,ov;
  if(m->p&FD){ u8 r=m->a; u8 br=add(m,r,(u8)~val,c,&rc,&ov);
    int16_t al=(int16_t)(r&0x0f)-(int16_t)(val&0x0f)-1; if(c)al++; if(al<0)al=((al-6)&0x0f)-0x10;
    int16_t a=(int16_t)(r&0xf0)-(int16_t)(val&0xf0)+al; if(a<0)a-=0x60;
    m->a=(u8)a; fl(m,FC,rc);fl(m,FV,ov);fl(m,FZ,br==0);fl(m,FN,br&0x80); }
  else { m->a=add(m,m->a,(u8)~val,c,&rc,&ov); fl(m,FC,rc);fl(m,FV,ov);nz(m,m->a); } }
static void cmp(M*m,u8 r,u8 v){ int rc,ov; u8 t=add(m,r,(u8)~v,1,&rc,&ov); fl(m,FC,rc); nz(m,t); }
static void branch(M*m,int flag,u16 address){
  if(address&0x80)address|=0xff00;
  if(!flag)return;
  u16 old=m->pc; rd(m,m->pc);
  u16 npc=m->pc+address; int pf=(old&0xff00)!=(npc&0xff00);
  m->pc=(old&0xff00)|(npc&0xff);
  if(pf){ rd(m,m->pc); if((address&0xff00)==0xff00)m->pc+=0xff00; else m->pc+=0x100; } }
// one call = one call of Gopher2600's CPU.ExecuteInstruction. Returns 0 when nothing was executed.
static int step(M*m){
  if(m->jam){ if(cyc_hook)cyc_hook(m); begin_cycle(m); end_cycle(m,0); return 0; }
  if(!m->rdy){ if(cyc_hook)cyc_hook(m); begin_cycle(m); end_cycle(m,0); return 0; }
  u8 o=rd(m,m->pc); m->pc++;
  const Def*d=&defs[o]; if(d->undoc)m->undoc=1;
  u16 address=0; u8 value=0;
  switch(d->mode){
  case M_IMPLIED: if(d->op==O_BRK){ rd(m,m->pc); m->pc++; } else rd(m,m->pc); break;
  case M_IMMEDIATE: value=rd(m,m->pc); m->pc++; break;
  case M_RELATIVE: address=rd(m,m->pc); m->pc++; break;
  case M_ABSOLUTE:
    if(d->bytes==3){ if(d->effect!=E_SUBROUTINE){ u8 l=rd(m,m->pc); m->pc++; u8 h=rd(m,m->pc); m->pc++; address=h<<8|l; } }
    else { address=rd(m,m->pc); m->pc++; }
    break;
  case M_INDIRECT: { u8 l=rd(m,m->pc); m->pc++; u8 h=rd(m,m->pc); m->pc++; u16 ia=h<<8|l;
    if((ia&0xff)==0xff){ u8 lo=rd(m,ia); u8 hi=rd(m,ia&0xff00); address=hi<<8|lo; } else address=rd16(m,ia); break; }
  case M_PREINDEXED: { u8 ia=rd(m,m->pc); m->pc++; rd(m,ia); address=rd16(m,(u8)(ia+m->x)); break; }
  case M_POSTINDEXED: { u16 ia=rd(m,m->pc); m->pc++; u16 ix=rd16(m,ia); u16 ad=m->y+(ix&0xff);
    int pf=d->ps&&((ad&0xff00)==0x100);
    if(pf||d->effect==E_WRITE||d->effect==E_MODIFY) rd(m,(ix&0xff00)|(ad&0xff));
    address=ad+(ix&0xff00); break; }
  default: { u8 idx=d->mode==M_ABSOLUTEX?m->x:m->y;
    if(d->bytes==3){ u8 l=rd(m,m->pc); m->pc++; u8 h=rd(m,m->pc); m->pc++; u16 ia=h<<8|l; u16 ad=idx+(ia&0xff);
      int pf=d->ps&&((ad&0xff00)==0x100);
      if(pf||d->effect==E_WRITE||d->effect==E_MODIFY) rd(m,(ia&0xff00)|(ad&0xff));
      address=ad+(ia&0xff00); }
    else { u8 ia=rd(m,m->pc); m->pc++; rd(m,ia); address=(u8)(ia+idx); } } }
  if(!(d->mode==M_IMPLIED||d->mode==M_IMMEDIATE)){
    if(d->effect==E_READ) value=rd(m,address);
    else if(d->effect==E_MODIFY){ value=rd(m,address); wr(m,address,value); } }
  int c=m->p&FC; u8 t;
  switch(d->op){
  case O_NOP:break;
  case O_CLI:fl(m,FI,0);break; case O_SEI:fl(m,FI,1);break; case O_CLC:fl(m,FC,0);break; case O_SEC:fl(m,FC,1);break;
  case O_CLD:fl(m,FD,0);break; case O_SED:fl(m,FD,1);break; case O_CLV:fl(m,FV,0);break;
  case O_PHA:wr(m,0x100|m->s,m->a);m->s--;break;
  case O_PLA:rd(m,0x100|m->s);m->s++;m->a=rd(m,0x100|m->s);nz(m,m->a);break;
  case O_PHP:wr(m,0x100|m->s,m->p|0x30);m->s--;break;
  case O_PLP:rd(m,0x100|m->s);m->s++;m->p=rd(m,0x100|m->s)&0xcf;break;
  case O_TXA:nz(m,m->a=m->x);break; case O_TAX:nz(m,m->x=m->a);break; case O_TAY:nz(m,m->y=m->a);break;
  case O_TYA:nz(m,m->a=m->y);break; case O_TSX:nz(m,m->x=m->s);break; case O_TXS:m->s=m->x;break;
  case O_EOR:nz(m,m->a^=value);break; case O_ORA:nz(m,m->a|=value);break; case O_AND:nz(m,m->a&=value);break;
  case O_LDA:nz(m,m->a=value);break; case O_LDX:nz(m,m->x=value);break; case O_LDY:nz(m,m->y=value);break;
  case O_STA:wr(m,address,m->a);break; case O_STX:wr(m,address,m->x);break; case O_STY:wr(m,address,m->y);break;
  case O_INX:nz(m,++m->x);break; case O_INY:nz(m,++m->y);break; case O_DEX:nz(m,--m->x);break; case O_DEY:nz(m,--m->y);break;
  case O_ASL: if(d->effect==E_MODIFY){ fl(m,FC,value&0x80); value<<=1; nz(m,value); } else { fl(m,FC,m->a&0x80); m->a<<=1; nz(m,m->a); value=m->a; } break;
  case O_LSR: if(d->effect==E_MODIFY){ fl(m,FC,value&1); value>>=1; nz(m,value); } else { fl(m,FC,m->a&1); m->a>>=1; nz(m,m->a); value=m->a; } break;
  case O_ROR: if(d->effect==E_MODIFY){ fl(m,FC,value&1); value=value>>1|(c?0x80:0); nz(m,value); } else { fl(m,FC,m->a&1); m->a=m->a>>1|(c?0x80:0); nz(m,m->a); } break;
  case O_ROL: if(d->effect==E_MODIFY){ fl(m,FC,value&0x80); value=value<<1|(c?1:0); nz(m,value); } else { fl(m,FC,m->a&0x80); m->a=m->a<<1|(c?1:0); nz(m,m->a); } break;
  case O_ADC:adc(m,value);break; case O_SBC:sbc(m,value);break;
  case O_INC:value++;nz(m,value);break; case O_DEC:value--;nz(m,value);break;
  case O_CMP:cmp(m,m->a,value);break; case O_CPX:cmp(m,m->x,value);break; case O_CPY:cmp(m,m->y,value);break;
  case O_BIT:fl(m,FN,value&0x80);fl(m,FV,value&0x40);fl(m,FZ,(value&m->a)==0);break;
  case O_JMP:m->pc=address;break;
  case O_BCC:branch(m,!(m->p&FC),address);break; case O_BCS:branch(m,m->p&FC,address);break;
  case O_BEQ:branch(m,m->p&FZ,address);break; case O_BMI:branch(m,m->p&FN,address);break;
  case O_BNE:branch(m,!(m->p&FZ),address);break; case O_BPL:branch(m,!(m->p&FN),address);break;
  case O_BVC:branch(m,!(m->p&FV),address);break; case O_BVS:branch(m,m->p&FV,address);break;
  case O_JSR:{ u8 l=rd(m,m->pc); m->pc++; rd(m,0x100|m->s); wr(m,0x100|m->s,m->pc>>8); m->s--; wr(m,0x100|m->s,(u8)m->pc); m->s--; u8 h=rd(m,m->pc); m->pc++; m->pc=h<<8|l; break; }
  case O_RTS:{ rd(m,0x100|m->s); m->s++; u16 ra=rd16(m,0x100|m->s); m->s++; m->pc=ra; rd(m,m->pc); m->pc++; break; }
  case O_BRK:{ wr(m,0x100|m->s,m->pc>>8); m->s--; wr(m,0x100|m->s,(u8)m->pc); m->s--; wr(m,0x100|m->s,m->p|0x30); m->s--; fl(m,FI,1); m->pc=rd16(m,0xfffe); break; }
  case O_RTI:{ rd(m,0x100|m->s); m->s++; m->p=rd(m,0x100|m->s)&0xcf; m->s++; u16 ra=rd16(m,0x100|m->s); m->s++; m->pc=ra; break; }
  case O_LAX: if(d->mode==M_IMMEDIATE)m->a=(m->a|0x00)&value; else m->a=value; nz(m,m->a); m->x=m->a; break;
  case O_DCP:value--; cmp(m,m->a,value); break;
  case O_ALR:m->a&=value; fl(m,FC,m->a&1); m->a>>=1; nz(m,m->a); break;
  case O_ANE:m->a=(m->a|0xee)&m->x&value; nz(m,m->a); break;
  case O_SAX:wr(m,address,m->a&m->x);break;
  case O_SBX:{ int rc,ov; m->x&=m->a; m->x=add(m,m->x,(u8)~value,1,&rc,&ov); fl(m,FC,rc); nz(m,m->x); break; }
  case O_ARR: if(!(m->p&FD)){ m->a&=value; m->a=m->a>>1|(c?0x80:0); nz(m,m->a); fl(m,FC,(m->a>>6)&1); fl(m,FV,((m->a>>6)^(m->a>>5))&1); }
    else { t=m->a&value; u8 ah=t>>4,al=t&0x0f; m->a=c?(0x80|(t>>1)):(t>>1); fl(m,FN,c); fl(m,FZ,m->a==0); fl(m,FV,((t^m->a)&0x40)==0x40);
      if(al+(al&1)>5)m->a=(m->a&0xf0)|((m->a+6)&0x0f); fl(m,FC,(ah+(ah&1))>5); if(m->p&FC)m->a+=0x60; } break;
  case O_SLO:fl(m,FC,value&0x80); value<<=1; m->a|=value; nz(m,m->a); break;
  case O_RLA:fl(m,FC,value&0x80); value=value<<1|(c?1:0); m->a&=value; nz(m,m->a); break;
  case O_ISC:value++; sbc(m,value); break;
  case O_ANC:m->a&=value; nz(m,m->a); fl(m,FC,m->a&0x80); break;
  case O_SRE:fl(m,FC,value&1); value>>=1; m->a^=value; nz(m,m->a); break;
  case O_RRA:fl(m,FC,value&1); value=value>>1|(c?0x80:0); adc(m,value); break;
  case O_SHA:wr(m,address,m->a&m->x&(u8)((address>>8)+1));break;
  case O_TAS:m->s=m->a&m->x; wr(m,address,m->s&(u8)((address>>8)+1));break;
  case O_SHY:wr(m,address,m->y&(u8)((address>>8)+1));break;
  case O_SHX:wr(m,address,m->x&(u8)((address>>8)+1));break;
  case O_LAS:m->s&=value; m->a=m->x=m->s; nz(m,m->s); break;
  case O_JAM:m->jam=1;break;
  }
  if(d->effect==E_MODIFY) wr(m,address,value);
  if(m->jpend){ // the JSR's low byte lands one slot lower, the slot it should have used keeps its old value, S ends one lower
    m->jpend=0; u8 lo=m->ram[(m->js0-1)&0x7f]; m->ram[(m->js0-1)&0x7f]=m->jold; m->ram[(m->js0-2)&0x7f]=lo; m->s=m->js0-3; }
  return 1; }
static void boot(M*m){ memset(m,0,sizeof*m); m->p=FI; m->s=0xfd; m->pc=rom[0x7fc]|rom[0x7fd]<<8; m->bus=rom[0x7fd];
  const char*riot=getenv("RIOT"); riot_stella=riot&&!strcmp(riot,"stella");
  m->divider=1024; m->ticks=1024; m->pa7=1; if(riot_stella){ m->intim=1; m->ticks=1023; } m->rdy=1; m->phase=WSYNC_PHASE;
  m->mux=0xff; m->swchb_raw=0x3f; m->line[4]=m->line[5]=1; drive_inpt(m); }
static void load_rom(const char*name){ FILE*f=fopen(name,"rb"); if(!f||fread(rom,1,2048,f)!=2048){fprintf(stderr,"cannot read %s\n",name);exit(2);} fclose(f); }
static u32 ramhash(const M*m){ u32 h=2166136261u; for(int i=0;i<128;i++){h^=m->ram[i];h*=16777619u;} return h; }
// the recording: same lines as the Gopher2600 replayer reads
typedef struct{ char kind; u64 cycle; u32 v; int bit; } Ev;
static Ev*evs; static u32 nev; static int noflip;
static void load_rec(const char*name){ FILE*f=fopen(name,"r"); if(!f){fprintf(stderr,"cannot read %s\n",name);exit(2);} char ln[256]; u32 cap=0;
  while(fgets(ln,sizeof ln,f)){ if(ln[0]=='#'||ln[0]=='\n')continue; Ev e={0}; char k; unsigned long long cy; unsigned v; int bit=0;
    if(sscanf(ln," %c %llu %x %d",&k,&cy,&v,&bit)<3)continue; e.kind=k;e.cycle=cy;e.v=v;e.bit=bit;
    if(nev==cap){cap=cap?cap*2:1024;evs=realloc(evs,cap*sizeof(Ev));} evs[nev++]=e; } fclose(f); }
static void apply_ev(M*m,const Ev*e){ switch(e->kind){
  case 'A':m->mux=e->v;break;
  case 'F':for(int i=0;i<6;i++)m->line[i]=(e->v>>i)&1; drive_inpt(m);break;
  case 'B':m->swchb_raw=0x34|(e->v&0xcb);break;
  case 'X':if(!noflip)m->ram[e->v&127]^=1<<e->bit;break;
  case 'J':if(!noflip){ if(!(m->pc&0x1000)||rom[m->pc&0x7ff]!=0x20){fprintf(stderr,"J line at cycle %llu: no JSR starts here (PC %04X)\n",(unsigned long long)m->cyc,m->pc);exit(2);}
      m->jpend=1; m->js0=m->s; m->jold=m->ram[(m->s-1)&0x7f]; } break; } }
static void rec_hook(M*m){ while(m->evi<nev&&evs[m->evi].cycle<=m->cyc)apply_ev(m,&evs[m->evi++]); }
