// fbplan GRAY FREE OUT BEAM H ALPHA: chooses the picture writes of the small payload (tools/tiny.py).
// GRAY: one 16x10 grey picture per source frame (two fields each), already in the order of the 20 RAM bytes, 8 pixels a byte, bit 0
// first. FREE: one byte a field, 1 if that field's write may go to the picture. OUT: two bytes a field, index (255 = none) and value.
// One write a field cannot follow every cut, so which byte to send is a plan, not a choice: a beam search over the contents of
// the 20 bytes. A wrong pixel costs how far its grey is from the middle, so an edge that lands on half a pixel is not chased.
// States are ranked by cost so far plus ALPHA times what they would cost over the next H fields if left alone.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
enum{N=20};
typedef uint8_t u8;
typedef struct{ u8 fb[N]; float cost,rank; int from; u8 i,v; } S;
static int nf; static u8*gray; static float*tab; // tab[frame][byte][value]
#define T(f,i) (tab+((size_t)((f)/2<nf?(f)/2:nf-1)*N+(i))*256)
static int cmp(const void*a,const void*b){ float d=((const S*)a)->rank-((const S*)b)->rank; return d<0?-1:d>0; }
int main(int c,char**v){ if(c<7)return 2; int W=atoi(v[4]),H=atoi(v[5]); float al=atof(v[6]);
  FILE*f=fopen(v[1],"rb"); fseek(f,0,SEEK_END); long n=ftell(f); rewind(f); gray=malloc(n); if(fread(gray,1,n,f)!=(size_t)n)return 2; fclose(f); nf=n/(N*8);
  int F=2*nf; u8*fr=malloc(F); f=fopen(v[2],"rb"); if(fread(fr,1,F,f)!=(size_t)F)return 2; fclose(f);
  tab=malloc(sizeof(float)*256*N*(size_t)nf);
  for(int k=0;k<nf;k++)for(int i=0;i<N;i++){ float*t=tab+((size_t)k*N+i)*256; u8*g=gray+((size_t)k*N+i)*8;
    for(int b=0;b<256;b++){ float e=0; for(int p=0;p<8;p++){ int on=g[p]>=128; if(on!=(b>>p&1))e+=.15f+.85f*(on?g[p]-127:128-g[p])/128.f; } t[b]=e; } }
  typedef struct{int from;u8 i,v;}B; B*back=malloc(sizeof(B)*(size_t)F*W); S*cur=calloc(W,sizeof(S)),*nx=malloc(sizeof(S)*W*(N*4+1)); int nc=1; cur[0].from=-1;
  float (*ah)[256]=malloc(sizeof(float)*N*256); int hs=1<<16; uint64_t*ht=malloc(8*hs);
  for(int t=0;t<F;t++){ // the write at the end of field t is seen from field t+1
    for(int i=0;i<N;i++){ memset(ah[i],0,1024); for(int h=2;h<=H+1;h++){ float*q=T(t+h,i); float w=al*(1.f-(float)(h-2)/H); for(int b=0;b<256;b++)ah[i][b]+=w*q[b]; } }
    u8 cand[N][4]; for(int i=0;i<N;i++){ int ds[3]={1,5,13}; for(int k=0;k<3;k++){ int fr2=(t+ds[k])/2; if(fr2>=nf)fr2=nf-1; u8*g=gray+((size_t)fr2*N+i)*8,b=0; for(int p=0;p<8;p++)b|=(g[p]>=128)<<p; cand[i][k]=b; }
      int best=0; for(int b=1;b<256;b++)if(ah[i][b]+T(t+1,i)[b]<ah[i][best]+T(t+1,i)[best])best=b; cand[i][3]=best; }
    int m=0; for(int s=0;s<nc;s++){ float now=0,a=0; for(int i=0;i<N;i++){ now+=T(t+1,i)[cur[s].fb[i]]; a+=ah[i][cur[s].fb[i]]; }
      S b=cur[s]; b.from=s; b.i=255; b.v=0; b.cost=cur[s].cost+now; b.rank=b.cost+a; nx[m++]=b;
      if(fr[t])for(int i=0;i<N;i++)for(int k=0;k<4;k++){ u8 o=cur[s].fb[i],w=cand[i][k]; if(w==o)continue; int dup=0; for(int j=0;j<k;j++)dup|=cand[i][j]==w; if(dup)continue;
        S x=b; x.fb[i]=w; x.i=i; x.v=w; x.cost+=T(t+1,i)[w]-T(t+1,i)[o]; x.rank=x.cost+a+ah[i][w]-ah[i][o]; nx[m++]=x; } }
    qsort(nx,m,sizeof(S),cmp); memset(ht,0,8*hs); nc=0;
    for(int s=0;s<m&&nc<W;s++){ uint64_t h=1469598103934665603ull; for(int i=0;i<N;i++){h^=nx[s].fb[i];h*=1099511628211ull;} h|=1; int p=h>>40&(hs-1); int seen=0; while(ht[p]){ if(ht[p]==h){seen=1;break;} p=(p+1)&(hs-1); } if(seen)continue; ht[p]=h;
      back[(size_t)t*W+nc]=(B){nx[s].from,nx[s].i,nx[s].v}; cur[nc++]=nx[s]; }
    float base=cur[0].cost; for(int s=0;s<nc;s++)if(cur[s].cost<base)base=cur[s].cost; (void)base; }
  int s=0; for(int k=1;k<nc;k++)if(cur[k].cost<cur[s].cost)s=k; fprintf(stderr,"cost %.0f\n",cur[s].cost);
  u8*o=malloc(2*F); for(int t=F-1;t>=0;t--){ B b=back[(size_t)t*W+s]; o[2*t]=b.i; o[2*t+1]=b.v; s=b.from; }
  f=fopen(v[3],"wb"); fwrite(o,1,2*F,f); fclose(f); return 0; }
