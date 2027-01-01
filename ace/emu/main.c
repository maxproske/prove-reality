// Replays a recording in the fast model and writes the same trace as the Gopher2600 replayer.
#include "emu.h"
// the recording is read as the run goes, so its size does not matter
static int fullram; static FILE*rf; static Ev nx; static int have; static u64 used;
static void rnext(void){ char ln[256]; have=0; while(rf&&fgets(ln,sizeof ln,rf)){ if(ln[0]=='#'||ln[0]=='\n')continue; char k; unsigned long long cy; unsigned v; int bit=0;
    if(sscanf(ln," %c %llu %x %d",&k,&cy,&v,&bit)<3)continue; nx=(Ev){k,cy,v,bit}; have=1; return; } }
static void stream_hook(M*m){ while(have&&nx.cycle<=m->cyc){ apply_ev(m,&nx); used++; rnext(); } }
static u64 th=1469598103934665603ull; static void thash(const u8*r){ for(int i=0;i<24;i++){th^=r[i];th*=1099511628211ull;} }
int main(int argc,char**argv){
  const char*romn="rom.a26",*rec=0,*trace=0,*colls=0; u64 cycles=0,from=0,to=~0ull; int text=0;
  for(int i=1;i<argc;i++){
    if(!strcmp(argv[i],"-rom"))romn=argv[++i]; else if(!strcmp(argv[i],"-rec"))rec=argv[++i];
    else if(!strcmp(argv[i],"-trace"))trace=argv[++i]; else if(!strcmp(argv[i],"-cycles"))cycles=strtoull(argv[++i],0,10);
    else if(!strcmp(argv[i],"-from"))from=strtoull(argv[++i],0,10); else if(!strcmp(argv[i],"-to"))to=strtoull(argv[++i],0,10);
    else if(!strcmp(argv[i],"-text"))text=1; else if(!strcmp(argv[i],"-noflip"))noflip=1; else if(!strcmp(argv[i],"-coll"))colls=argv[++i];
    else if(!strcmp(argv[i],"-fullram"))fullram=1; else {fprintf(stderr,"unknown %s\n",argv[i]);return 2;} }
  load_rom(romn); if(rec){rf=fopen(rec,"r"); if(!rf){fprintf(stderr,"cannot read %s\n",rec);return 2;} rnext();}
  // -coll: lines "cycle reg value" measured in Gopher2600; merged into the run as they fall due
  u64 cc[64]; int cr[64],cv[64],ncoll=0,ci=0;
  if(colls){ FILE*f=fopen(colls,"r"); unsigned long long a; int r; unsigned v; while(f&&fscanf(f,"%llu %d %x",&a,&r,&v)==3&&ncoll<64){cc[ncoll]=a;cr[ncoll]=r;cv[ncoll]=v;ncoll++;} if(f)fclose(f); }
  M m; boot(&m); cyc_hook=stream_hook; stream_hook(&m);
  FILE*tf=trace?fopen(trace,"wb"):0; u8 r[24];
  while(!cycles||m.cyc<cycles){
    while(ci<ncoll&&cc[ci]<=m.cyc){m.coll[cr[ci]]=cv[ci];ci++;}
    stream_hook(&m);
    if(m.rdy){
      { memset(r,0,24); memcpy(r,&m.cyc,8); r[8]=m.pc; r[9]=m.pc>>8; r[10]=m.a;r[11]=m.x;r[12]=m.y;r[13]=m.s;r[14]=m.p&0xcf;r[15]=m.intim;r[16]=m.bus; u32 h=ramhash(&m); memcpy(r+18,&h,4); thash(r); }
      if(tf&&m.cyc>=from&&m.cyc<=to){
        if(text)fprintf(tf,"%llu %04X a%02X x%02X y%02X s%02X p%02X t%02X b%02X r%08X\n",(unsigned long long)m.cyc,m.pc,m.a,m.x,m.y,m.s,m.p&0xcf,m.intim,m.bus,ramhash(&m));
        else { memset(r,0,24); memcpy(r,&m.cyc,8); r[8]=m.pc; r[9]=m.pc>>8; r[10]=m.a;r[11]=m.x;r[12]=m.y;r[13]=m.s;r[14]=m.p&0xcf;r[15]=m.intim;r[16]=m.bus; u32 h=ramhash(&m); memcpy(r+18,&h,4); fwrite(r,1,24,tf); if(fullram)fwrite(m.ram,1,128,tf); } }
      if(m.jam){printf("CPU jammed at PC=%04X at cycle %llu\n",m.pc,(unsigned long long)m.cyc);break;}
    }
    step(&m);
  }
  if(tf)fclose(tf);
  printf("end: cycle %llu PC=%04X A=%02X X=%02X Y=%02X S=%02X P=%02X INTIM=%02X events %llu\n",(unsigned long long)m.cyc,m.pc,m.a,m.x,m.y,m.s,m.p|0x30,m.intim,(unsigned long long)used);
  printf("trace hash %016llx\n",(unsigned long long)th);
  return 0; }
