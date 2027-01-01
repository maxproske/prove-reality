// boot ARM.rec RTSCYCLE PAYLOAD.bin OUT.rec [-stream FILE]
// Takes the arming race, flips bit 4 of RAM $FF at RTSCYCLE and drives the two controller ports and the
// console switches so that the payload (up to 72 bytes) is written to RAM $84.. and entered at $84.
// With -stream, the bytes of FILE are then served to the payload's reads of SWCHA, in order.
#include "emu.h"
#include "feed.h"
static void A(int v){fpush(&fa,v);} static void B(int v){fpush(&fb,v);}
static void die(M*m,const char*s){ fprintf(stderr,"boot: %s at cycle %llu PC=%04X A=%02X X=%02X Y=%02X P=%02X INTIM=%02X\n",s,(unsigned long long)m->cyc,m->pc,m->a,m->x,m->y,m->p,m->intim); exit(4); }
int main(int c,char**v){ load_rom("rom.a26"); load_rec(v[1]); u64 at=strtoull(v[2],0,10);
  u8 pay[72]; FILE*pf=fopen(v[3],"rb"); int np=pf?fread(pay,1,72,pf):0; if(pf)fclose(pf); if(np<1){fprintf(stderr,"no payload\n");return 2;}
  const char*stream=0; u64 extra=0; for(int i=5;i<c;i++){ if(!strcmp(v[i],"-stream"))stream=v[++i]; else if(!strcmp(v[i],"-run"))extra=strtoull(v[++i],0,10); }
  feed_out=fopen(v[4],"w");
  M m; boot(&m); cyc_hook=rec_hook; rec_hook(&m); while(m.cyc<at)step(&m); rec_hook(&m); cyc_hook=0;
  if(m.cyc!=at||m.pc!=0xF52C||m.ram[0x7f]!=0xf1||m.ram[0x7e]!=0x66)die(&m,"not at the RTS with $F1 $66 on the stack");
  for(u32 i=0;i<m.evi;i++)fprintf(feed_out,"%c %llu %02x\n",evs[i].kind,(unsigned long long)evs[i].cycle,evs[i].v);
  fa.cur=m.mux; fb.cur=m.swchb_raw; fa.last=fb.last=at;   // nothing changes before the flip
  m.coll[2]=m.coll[3]=0x80;                                 // CXP0FB, CXP1FB: set since the ninth frame (checked against Gopher2600)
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
  // tight loop: one SWCHA instruction, then BVC back to it
  A(0xD6);A(0xD6);A(0xD6);     // DEC $00,X x3: pointer $0280
  A(0xA1);A(0xFF);A(0x81);     // SWCHA latch=$FF
  A(0xB4);                     // LDY $00,X  Y=$80
  A(0xA1);A(0x4C);A(0x91);     // [$80]=$4C
  A(0xA1);A(0x80);A(0xF6);A(0x81); // SWACNT=$80: the operand byte is now $80
  A(0xA6);                     // LDX $80    X=$4C
  A(0xD6);                     // DEC $80,X  pointer $0280
  A(0xA1);A(0x04);A(0x85);     // [$80]=$04: with Y=$80, ($80),Y is $84
  for(int i=0;i<np;i++){ A(0xA1);A(pay[i]);A(0x91);A(0xE6); }  // LDA ($80,X) / STA ($80),Y / INC $80
  A(0xA1);A(0x1C);A(0xF6);A(0x81); // SWACNT=$1C
  A(0x6C);                     // JMP ($501C): ROM $F01C holds $84 $25
  size_t boot_reads=fa.n;
  if(stream){ FILE*sf=fopen(stream,"rb"); if(!sf){fprintf(stderr,"no stream\n");return 2;} int ch; while((ch=fgetc(sf))!=EOF)A(ch); fclose(sf); }
  port_hook=feed_hook;
  step(&m); int n=0; while(!((m.pc&0x1280)==0x0280)&&n<60&&!m.jam){step(&m);n++;}
  if((m.pc&0x1fff)!=0x0280)die(&m,"the slide did not reach $0280");
  fprintf(stderr,"at $0280: cycle %llu (+%llu) A=%02X X=%02X Y=%02X P=%02X INTIM=%02X\n",(unsigned long long)m.cyc,(unsigned long long)(m.cyc-at),m.a,m.x,m.y,m.p,m.intim);
  u64 lim=m.cyc+400+2000+(u64)np*40; int inram=0;
  while(m.cyc<lim&&!m.jam){ u16 pc=m.pc; int ram=!(pc&0x1000)&&(pc&0x280)==0x80, riot=!(pc&0x1000)&&(pc&0x280)==0x280; if(ram&&(pc&0xff)==0x84&&fa.i==boot_reads){inram=1;break;} if(!riot)die(&m,"left the RIOT page"); step(&m); }
  if(!inram)die(&m,"the payload was not entered");
  for(int i=0;i<np;i++)if(m.ram[4+i]!=pay[i])die(&m,"payload mismatch in RAM");
  fprintf(stderr,"payload entered at %04X: cycle %llu, %d bytes exact, V=%d, least spacing between differing reads %llu cycles\n",m.pc,(unsigned long long)m.cyc,np,!!(m.p&FV),(unsigned long long)feed_min_gap);
  printf("%llu\n",(unsigned long long)m.cyc);
  if(stream||extra){ u64 end=extra?m.cyc+extra:~0ull; while(m.cyc<end&&!m.jam&&(fa.i<fa.n||extra))step(&m);
    printf("%llu\n",(unsigned long long)m.cyc); fprintf(stderr,"stream: %zu of %zu bytes read by cycle %llu PC=%04X\n",fa.i-boot_reads,fa.n-boot_reads,(unsigned long long)m.cyc,m.pc); }
  pflush(0); fclose(feed_out); return 0; }
