// seek REC JSRCYCLE INPT SWITCHES [MAXLEVEL] [CAP] [J...]: is there a loader that never moves the console switches?
// Replays REC to the JSR at JSRCYCLE, gives it the stack-skip fault, holds the six INPT lines at INPT through the
// slide and the console switches at SWITCHES (hex, as SWCHB reads them) from the fault on. Then searches, breadth
// first, over what the joystick lines show at each read of SWCHA: one opcode per pass through the RIOT window, and a
// data byte when the same pass reads the port again. A pass ends when the PC is at the start of a mirror of the port.
// Goal: the switch byte reads as a branch back to the same mirror (operand $FC) that the loader can keep taken
// (BCS, BCC, BVC, BVS, or BMI/BNE, which the pointer steps keep), with X still at a pointer into the port.
// J...: joystick opcodes (hex) for the first passes, given and not searched (J/W: with the switches at W for that pass,
// which is how to check the search against a loader that is known). Without them the search drowns: about
// ten times more states each pass.
// Once X is at a pointer into the port, passes that lose it are not followed.
// RIOT=stella in the environment searches under Stella's timer rule.
#include "emu.h"
static int jv,dv,nread; static void hook(M*m,int reg){ if(reg==0){ m->mux=nread++?dv:jv; } }
typedef struct { M m; u8 path[40]; u8 n; } Node;
static u64 key(const M*m){ u64 h=1469598103934665603ull;
#define MIX(v) h=(h^(u64)(v))*1099511628211ull
  // RAM: only the cells the registers can reach next, and the ones the known route to the pointer goes through
  MIX(m->ram[0x70]);MIX(m->ram[0x02]);MIX(m->ram[0x4c]);MIX(m->ram[0x4d]);MIX(m->ram[0x7f]);
  if(m->x>=0x80){MIX(m->ram[m->x-0x80]);MIX(m->ram[(m->x-0x7f)&0x7f]);} if(m->y>=0x80)MIX(m->ram[m->y-0x80]);
  MIX(m->a);MIX(m->x);MIX(m->y);MIX(m->s);MIX(m->p&0xcf);MIX(m->pc);MIX(m->intim);MIX(m->expired);MIX(m->pa7);MIX(m->ticks);MIX(m->divider);MIX(m->wrapped);
  MIX(m->swcha_w);MIX(m->swacnt);MIX(m->swchb_w);MIX(m->swbcnt);MIX(m->latch);MIX(m->rdy);
  return h; }
static u64*seen; static u64 smask,nseen;
static int fresh(u64 k){ if(!k)k=1; u64 i=k&smask; while(seen[i]){ if(seen[i]==k)return 0; i=(i+1)&smask; } seen[i]=k; nseen++; return 1; }
// one pass: 1 = at the start of a mirror again, 0 = dead
static int pass(M*m,int j,int d){ jv=j; dv=d; nread=0; int n=0;
  do{ step(m); if(m->jam||(m->pc&0x1280)!=0x0280||++n>7||!m->rdy)return 0; } while(m->pc&7);
  return 1; }
static u8 swchb(const M*m){ return (~m->swbcnt&m->swchb_raw)|(m->swchb_w&m->swbcnt); }
static int ptr(const M*m){ if(m->x<0x80||m->x==0xff)return 0; u8 lo=m->ram[m->x-0x80],hi=m->ram[m->x-0x7f]; return (hi&0x12)==0x02&&(lo&0x84)==0x80; } // ($00,X) is a port register
static int goal(const M*m,u16 start){ if(m->pc!=start||m->swbcnt!=0xfc)return 0; u8 v=swchb(m);
  int ok=(v==0xb0&&(m->p&FC))||(v==0x90&&!(m->p&FC))||(v==0x50&&!(m->p&FV))||(v==0x70&&(m->p&FV))||(v==0x30&&(m->p&FN))||(v==0xd0&&!(m->p&FZ));
  return ok&&ptr(m); }
static void show(const Node*q,const M*m){ printf("FOUND %d reads:",q->n); for(int i=0;i<q->n;i++)printf(" %02X",q->path[i]);
  printf("\n   loop at %04X, switches read %02X FC, A=%02X X=%02X Y=%02X P=%02X pointer %02X%02X latch %02X SWACNT %02X INTIM %02X\n",m->pc,swchb(m),m->a,m->x,m->y,m->p,m->ram[m->x-0x7f],m->ram[m->x-0x80],m->swchb_w,m->swacnt,m->intim); }
int main(int c,char**v){ if(c<5){fprintf(stderr,"seek REC JSRCYCLE INPT SWITCHES [MAXLEVEL] [CAP]\n");return 2;}
  load_rom("rom.a26"); load_rec(v[1]); u64 at=strtoull(v[2],0,10); int k=strtol(v[3],0,16); int sw=strtol(v[4],0,16); int maxl=c>5?atoi(v[5]):16; size_t cap=c>6?strtoull(v[6],0,10):1500000;
  M m; boot(&m); cyc_hook=rec_hook; rec_hook(&m); while(m.cyc<at)step(&m); rec_hook(&m); cyc_hook=0;
  m.coll[2]=m.coll[3]=0x80; m.jpend=1; m.js0=m.s; m.jold=m.ram[(m.s-1)&0x7f]; m.swchb_raw=0x34|(sw&0xcb);
  while(m.pc&0x1000)step(&m); for(int i=0;i<6;i++)m.line[i]=(k>>i)&1; drive_inpt(&m);
  while(!(m.pc&0x1000)&&!(m.pc&0x80)&&!m.jam)step(&m);
  if((m.pc&0x13ff)!=0x0280){printf("the slide did not reach the port\n");return 1;}
  for(int i=0;i<6;i++)m.line[i]=i>3; drive_inpt(&m);
  printf("arrive %04X A=%02X X=%02X Y=%02X P=%02X INTIM=%02X, switches held at %02X (%s timer)\n",m.pc,m.a,m.x,m.y,m.p,m.intim,m.swchb_raw,riot_stella?"Stella's":"Gopher2600's");
  port_hook=hook; smask=(1ull<<27)-1; seen=calloc(smask+1,8);
  static const u8 data[]={0x00,0x04,0x0c,0x30,0x33,0x50,0x70,0x7f,0x80,0x81,0x82,0x83,0x90,0xb0,0xd0,0xf0,0xf6,0xfc,0xfe,0xff};
  Node*cur=malloc(sizeof(Node)*cap),*nxt=malloc(sizeof(Node)*cap); size_t nc=1,nn; int found=0;
  Node first; first.n=0; for(int i=7;i<c;i++){ unsigned j,w; u8 held=m.swchb_raw; if(sscanf(v[i],"%x/%x",&j,&w)==2)m.swchb_raw=0x34|(w&0xcb); else j=strtol(v[i],0,16); int ok=pass(&m,j,0xa5); m.swchb_raw=held; if(!ok){printf("the given pass %s dies\n",v[i]);return 1;} first.path[first.n++]=j; }
  first.m=m; cur[0]=first; printf("after %d given passes: PC=%04X A=%02X X=%02X Y=%02X P=%02X INTIM=%02X\n",first.n,m.pc,m.a,m.x,m.y,m.p,m.intim);
  for(int lev=1;lev<=maxl&&nc&&found<12;lev++){ nn=0; u64 dead=0,full=0,lost=0;
    for(size_t q=0;q<nc&&found<12;q++){ u16 start=cur[q].m.pc; int had=ptr(&cur[q].m);
      for(int j=0;j<256;j++){ const Def*d=&defs[j]; if(d->bytes!=2)continue;
        for(int di=-1;di<(int)sizeof data;di++){ M t=cur[q].m; int dd=di<0?0xa5:data[di];
          int ok=pass(&t,j,dd); int two=nread>1;
          if(di<0&&two)continue;                 // the pass read the port twice: try the data bytes instead
          if(ok&&had&&!ptr(&t)){ ok=0; lost++; }  // once X is at the pointer, a pass that loses it is not followed
          if(ok){ Node x; x.m=t; memcpy(x.path,cur[q].path,cur[q].n); x.n=cur[q].n; x.path[x.n++]=j; if(two)x.path[x.n++]=dd;
            if(goal(&t,start)){ found++; show(&x,&t); }
            else if(x.n<38&&fresh(key(&t))){ if(nn<cap)nxt[nn++]=x; else full++; } }
          else dead++;
          if(!two)break; } } }
    printf("pass %d: %zu states kept, %llu dead ends, %llu lost the pointer, %llu dropped (cap)\n",lev,nn,(unsigned long long)dead,(unsigned long long)lost,(unsigned long long)full); fflush(stdout);
    Node*sw2=cur; cur=nxt; nxt=sw2; nc=nn; }
  if(!found)printf("no loader found\n"); return 0; }
