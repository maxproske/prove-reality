// boot ARM.rec CYCLE PAYLOAD.bin OUT.rec [-jsr] [-first FILE [-idle N]] [-stream FILE] [-release]
// Takes the arming race, injects one fault at CYCLE and drives the two controller ports and the console
// switches so that the payload (up to 72 bytes) is written to RAM $84.. and entered at $84.
// With -first, FILE is loaded and run first (after N idle turns of the loader's loop); it must come back to the
// loader at $02F8, and then the payload is loaded. The fault is a flip of bit 4 of RAM $FF at an RTS, or with -jsr the transistor fault at a JSR.
// With -release, the console switches go back to rest once the payload has been entered.
// With -stream, the bytes of FILE are then served to the payload's reads of SWCHA, in order.
#include "emu.h"
#include "feed.h"
static void A(int v){fpush(&fa,v);} static void B(int v){fpush(&fb,v);}
static void die(M*m,const char*s){ fprintf(stderr,"boot: %s at cycle %llu PC=%04X A=%02X X=%02X Y=%02X P=%02X INTIM=%02X\n",s,(unsigned long long)m->cyc,m->pc,m->a,m->x,m->y,m->p,m->intim); exit(4); }
// the tight loop: one SWCHA instruction, then a branch back to it. Writes n bytes to $84.. and jumps there,
// after idle turns of the loop that do nothing (6 cycles each), to choose the scanline the program starts on.
static void tight(u8*pay,int n,int idle,int decs){
  for(int i=0;i<decs;i++)A(0xD6); // DEC $00,X: pointer $0280 (from $0283, from $0282 on the Stella route, or from $0281 after an earlier load)
  A(0xA1);A(0xFF);A(0x81);     // SWCHA latch=$FF
  A(0xB4);                     // LDY $00,X  Y=$80
  A(0xA1);A(0x4C);A(0x91);     // [$80]=$4C
  A(0xA1);A(0x80);A(0xF6);A(0x81); // SWACNT=$80: the operand byte is now $80
  A(0xA6);                     // LDX $80    X=$4C
  A(0xD6);                     // DEC $80,X  pointer $0280
  A(0xA1);A(0x04);A(0x85);     // [$80]=$04: with Y=$80, ($80),Y is $84
  for(int i=0;i<n;i++){ A(0xA1);A(pay[i]);A(0x91);A(0xE6); }  // LDA ($80,X) / STA ($80),Y / INC $80
  for(int i=0;i<idle;i++)A(0xA4); // LDY $80
  A(0xA1);A(0x1C);A(0xF6);A(0x81); // SWACNT=$1C
  A(0x6C); }                   // JMP ($xx1C): ROM $F01C holds $84 $25
static int enter(M*m,u8*pay,int n,u64 lim){ // run the loader until the program is entered at $84 with every queued byte used
  while(m->cyc<lim&&!m->jam){ u16 pc=m->pc; int ram=!(pc&0x1000)&&(pc&0x280)==0x80, riot=!(pc&0x1000)&&(pc&0x280)==0x280; if(ram&&(pc&0xff)==0x84&&fa.i==fa.n){ for(int i=0;i<n;i++)if(m->ram[4+i]!=pay[i])die(m,"payload mismatch in RAM"); return 1; } if(!riot)die(m,"left the RIOT page"); step(m); }
  die(m,"the payload was not entered"); return 0; }
int main(int c,char**v){ load_rom("rom.a26"); load_rec(v[1]); u64 at=strtoull(v[2],0,10);
  u8 pay[72]; FILE*pf=fopen(v[3],"rb"); int np=pf?fread(pay,1,72,pf):0; if(pf)fclose(pf); if(np<1){fprintf(stderr,"no payload\n");return 2;}
  const char*stream=0,*firstf=0; u64 extra=0; int jsr=0,idle=0,release=0; for(int i=5;i<c;i++){ if(!strcmp(v[i],"-stream"))stream=v[++i]; else if(!strcmp(v[i],"-jsr"))jsr=1; else if(!strcmp(v[i],"-release"))release=1; else if(!strcmp(v[i],"-first"))firstf=v[++i]; else if(!strcmp(v[i],"-idle"))idle=atoi(v[++i]); else if(!strcmp(v[i],"-run"))extra=strtoull(v[++i],0,10); }
  feed_out=fopen(v[4],"w");
  M m; boot(&m); cyc_hook=rec_hook; rec_hook(&m); while(m.cyc<at)step(&m); rec_hook(&m); cyc_hook=0;
  for(u32 i=0;i<m.evi;i++)fprintf(feed_out,"%c %llu %02x\n",evs[i].kind,(unsigned long long)evs[i].cycle,evs[i].v);
  m.coll[2]=m.coll[3]=0x80;                                 // CXP0FB, CXP1FB: set since the ninth frame (checked against Gopher2600)
  if(jsr){ // the transistor fault: this JSR stores its low byte one slot too low and leaves S one lower
    if(m.cyc!=at||rom[m.pc&0x7ff]!=0x20)die(&m,"no JSR starts here");
    m.jpend=1; m.js0=m.s; m.jold=m.ram[(m.s-1)&0x7f]; fprintf(feed_out,"J %llu 0\n",(unsigned long long)at);
    for(int i=0;i<6;i++)m.line[i]=i==0; drive_inpt(&m); fprintf(feed_out,"F %llu 01\n",(unsigned long long)at);  // steers the slide through the TIA mirror
    while(m.pc&0x1000)step(&m);                             // the subroutine runs and returns to $6658
    fa.cur=m.mux; fb.cur=m.swchb_raw; fa.last=fb.last=m.cyc;
    if(riot_stella){
    // Stella's timer holds $26 for 39 more cycles after the first fetch, then $25 and $24 for 64 cycles each, so the
    // timer bytes run as ROL, AND and BIT for longer and A cannot be carried through them. Nothing here needs A: the
    // port registers are changed in place by DCP and SLO through the pointer. Ten windows, and the loop stays in the tenth.
    A(0x03);          B(0xB6);   // SLO ($00,X) 8 cycles of nothing*  LDX $00,Y  X=[$FF]=$F0
    A(0xC5);          B(0x76);   // CMP $00 (carry set)               ROR $00,X  [$F0]=$80
    A(0xF6);          B(0xF6);   // INC $00,X  $81                    INC $00,X  $82
    A(0xB4);          B(0xB6);   // LDY $00,X  Y=$82                  LDX $00,Y  X=[$82]=$CC
    A(0xF6);          B(0xF6);   // INC $00,X  pointer $0281          INC $00,X  pointer $0282
    // * it shifts TIA register 0 in place and writes 0 back. DCP, as on the Gopher2600 route, writes $FF: eight cycles of
    //   VSYNC, which Stella's television takes as the end of a frame
    A(0xC3); B(0x34); B(0x34);   // DCP ($00,X) SWCHB reads $34, latch=$33            NOP $00,X
    A(0xF6);          B(0x34);   // INC $00,X  pointer $0283          NOP $00,X
    A(0xC3);          B(0x34);   // DCP ($00,X) SWBCNT=$FF: SWCHB reads $33, RLA ($FF),Y: a write to the cartridge, nothing
    A(0x03);          B(0x35);   // SLO ($00,X) SWBCNT=$FE: SWCHB reads $33 again (bit 0 from the switches), RLA ($FE),Y
    A(0x03);          B(0x34);   // SLO ($00,X) SWBCNT=$FC, carry set, A negative: SWCHB reads $30 with operand $FC, BMI -4
    // the loop, still on BMI: every instruction leaves N set
    A(0xD6); A(0xD6); A(0xD6);   // DEC $00,X x3  pointer $0280
    A(0xA1); A(0xB0);            // LDA ($00,X) port: $B0
    A(0xF6); A(0xF6);            // INC $00,X x2  pointer $0282
    A(0x81);                     // STA ($00,X) SWCHB latch=$B0: BCS -4, and the carry stays set
    } else {
    // slow windows. The timer bytes run after each one: ROL, then AND (A is lost), then BIT (A is kept)
    A(0xC3);          B(0xB6);   // DCP ($00,X) 8 cycles of nothing   LDX $00,Y  X=[$FF]=$F0
    A(0xC5);          B(0x76);   // CMP $00 (carry set)               ROR $00,X  [$F0]=$80
    A(0xF6);          B(0xF6);   // INC $00,X  $81                    INC $00,X  $82
    A(0xB4);          B(0xB6);   // LDY $00,X  Y=$82                  LDX $00,Y  X=[$82]=$CC
    A(0xA1); A(0x04); B(0xF6);   // LDA ($00,X) port: $04             INC $00,X  pointer $0281
    A(0xF6);          B(0xF6);   // INC $00,X  pointer $0282          INC $00,X  pointer $0283
    A(0x81);          B(0xF4);   // STA ($00,X) SWBCNT=$04: SWCHB reads $F0, BEQ +4 over the timer bytes
    // creeping: one SWCHA instruction, then SWCHB reads $B0, BCS +4 to the next mirror of the port
    A(0xC5);          B(0xB4);   // CMP $00 (carry set, and it stays set)
    A(0x94);                     // STY $00,X  pointer $0282
    A(0xA1);                     // LDA ($00,X) SWCHB itself: $B0
    A(0x81);                     // STA ($00,X) SWCHB latch=$B0
    A(0x95);                     // STA $00,X  pointer $02B0, a mirror of the port
    A(0xA1); A(0xFC);            // LDA ($00,X) port: $FC
    A(0x94);                     // STY $00,X  pointer $0282
    A(0xF6);                     // INC $00,X  pointer $0283
    A(0x81);                     // STA ($00,X) SWBCNT=$FC: SWCHB reads $B0 with operand $FC, BCS -4
    }
  } else {
    if(m.cyc!=at||m.pc!=0xF52C||m.ram[0x7f]!=0xf1||m.ram[0x7e]!=0x66)die(&m,"not at the RTS with $F1 $66 on the stack");
    fa.cur=m.mux; fb.cur=m.swchb_raw; fa.last=fb.last=at;   // nothing changes before the flip
    m.ram[0x7f]^=0x10; fprintf(feed_out,"X %llu 7f 4\n",(unsigned long long)at);
    // slow windows: SWCHA opcode, its data if it reads the port, then the console switches as the next opcode
    A(0xC5);          B(0xB6);   // CMP $00 (carry set)            LDX $00,Y  X=$E1
    A(0x76);          B(0xF6);   // ROR $00,X  [$E1]=$80           INC $00,X  $81
    A(0xF6);          B(0xB4);   // INC $00,X  $82                 LDY $00,X  Y=$82
    A(0xB6);          B(0xF4);   // LDX $00,Y  X=[$82]=$CC         NOP $00,X
    A(0xA1); A(0xFC); B(0xF4);   // LDA ($00,X) port: $FC
    A(0x91);          B(0xF4);   // STA ($00),Y [$82]=$FC
    A(0xA1); A(0x50); B(0xF6);   // LDA ($00,X) port: $50          INC $00,X  pointer $0281
    A(0xF6);          B(0xF4);   // INC $00,X  pointer $0282
    A(0x81);          B(0xF6);   // STA ($00,X) SWCHB latch=$50    INC $00,X  pointer $0283
    A(0xB1);          B(0xF4);   // LDA ($00),Y A=$FC
    A(0x81);          B(0xF4);   // STA ($00,X) SWBCNT=$FC: SWCHB now reads $50, BVC -4
  }
  u8 first[72]; int nf=0; if(firstf){ FILE*f=fopen(firstf,"rb"); nf=f?fread(first,1,72,f):0; if(f)fclose(f); if(nf<1){fprintf(stderr,"no first payload\n");return 2;} }
  int decs=jsr&&riot_stella?2:3; if(nf)tight(first,nf,idle,decs); else tight(pay,np,0,decs);
  port_hook=feed_hook;
  if(!jsr)step(&m); int n=0; while(!((m.pc&0x1280)==0x0280)&&n<60&&!m.jam){step(&m);n++;}
  if((m.pc&0x13ff)!=0x0280)die(&m,"the slide did not reach the port");
  if(jsr){ for(int i=0;i<6;i++)m.line[i]=i>3; drive_inpt(&m); pemit('F',m.cyc,0x30); }
  fprintf(stderr,"at the port: cycle %llu (+%llu) A=%02X X=%02X Y=%02X P=%02X INTIM=%02X\n",(unsigned long long)m.cyc,(unsigned long long)(m.cyc-at),m.a,m.x,m.y,m.p,m.intim);
  if(nf){ enter(&m,first,nf,m.cyc+2400+(u64)nf*40+(u64)idle*6);
    fprintf(stderr,"first program entered at cycle %llu\n",(unsigned long long)m.cyc);
    u64 lim=m.cyc+400ull*262*76; while((m.pc&0x13ff)!=0x02F8&&m.cyc<lim&&!m.jam)step(&m);   // it runs on its own, then jumps back into the loop
    if((m.pc&0x13ff)!=0x02F8)die(&m,"the first program did not come back to the loader");
    fprintf(stderr,"back in the loader at cycle %llu\n",(unsigned long long)m.cyc);
    tight(pay,np,0,1); }
  size_t boot_reads=fa.n;
  if(stream){ FILE*sf=fopen(stream,"rb"); if(!sf){fprintf(stderr,"no stream\n");return 2;} int ch; while((ch=fgetc(sf))!=EOF)A(ch); fclose(sf); }
  { size_t all=fa.n; fa.n=boot_reads; enter(&m,pay,np,m.cyc+2400+(u64)np*40); fa.n=all; }
  fprintf(stderr,"payload entered at %04X: cycle %llu, %d bytes exact, V=%d, least spacing between differing reads %llu cycles\n",m.pc,(unsigned long long)m.cyc,np,!!(m.p&FV),(unsigned long long)feed_min_gap);
  if(release&&fb.cur!=0x3f){ pemit('B',m.cyc,0x3f); fb.cur=0x3f; m.swchb_raw=0x34|(0x3f&0xcb); }
  printf("%llu\n",(unsigned long long)m.cyc);
  if(stream||extra){ u64 end=extra?m.cyc+extra:~0ull; while(m.cyc<end&&!m.jam&&(fa.i<fa.n||extra))step(&m);
    printf("%llu\n",(unsigned long long)m.cyc); fprintf(stderr,"stream: %zu of %zu bytes read by cycle %llu PC=%04X\n",fa.i-boot_reads,fa.n-boot_reads,(unsigned long long)m.cyc,m.pc); }
  pflush(0); fclose(feed_out); return 0; }
