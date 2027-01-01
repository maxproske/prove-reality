// The input director. A program is a queue of values for successive CPU reads of SWCHA and a queue of
// console-switch settings for successive reads of SWCHB. While the fast model runs, the director gives
// each read its value and writes the recording: every change of the lines is placed midway between the
// last read that needed the old value and the first read that needs the new one.
typedef struct { u8*q; size_t n,i,cap; u64 last; int cur; char kind; } Fifo;
static Fifo fa={.kind='A',.cur=0xff},fb={.kind='B',.cur=0x37};
static FILE*feed_out; static u64 feed_min_gap=~0ull; static u64 feed_reads;
// changes on different lines can be found out of time order by a few cycles; a short sorted buffer restores it
typedef struct{u64 c;char k;u8 v;}Pend; static Pend pend[64]; static int npend;
static void pflush(int keep){ while(npend>keep){ fprintf(feed_out,"%c %llu %02x\n",pend[0].k,(unsigned long long)pend[0].c,pend[0].v); memmove(pend,pend+1,(--npend)*sizeof(Pend)); } }
static void pemit(char k,u64 c,u8 v){ int i=npend++; while(i>0&&pend[i-1].c>c){pend[i]=pend[i-1];i--;} pend[i]=(Pend){c,k,v}; pflush(48); }
static void fpush(Fifo*f,int v){ if(f->n==f->cap){f->cap=f->cap?f->cap*2:4096;f->q=realloc(f->q,f->cap);} f->q[f->n++]=v; }
static void fserve(M*m,Fifo*f){ u64 c=m->cyc+1; // this read happens during cycle c
  if(f->i<f->n){ int v=f->q[f->i++]; if(v!=f->cur){ u64 lo=f->last,hi=c-1; if(hi<lo){fprintf(stderr,"feed: no room for a change before cycle %llu\n",(unsigned long long)c);exit(3);}
      if(c-f->last<feed_min_gap)feed_min_gap=c-f->last;
      pemit(f->kind,(lo+hi)/2,v); f->cur=v; } }
  else if(f->kind=='A'){fprintf(stderr,"feed: SWCHA read at cycle %llu with nothing queued (PC %04X)\n",(unsigned long long)c,m->pc);exit(3);}
  f->last=c; feed_reads++;
  if(f->kind=='A')m->mux=f->cur; else m->swchb_raw=0x34|(f->cur&0xcb); }
static void feed_hook(M*m,int reg){ if(reg==0)fserve(m,&fa); else if(reg==2)fserve(m,&fb); }
