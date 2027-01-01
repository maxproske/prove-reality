// cells GREY LAMBDA OUT: plans the picture of the smallest payload (tools/small.py) so that every byte sent pays for itself.
// GREY: 16x12 grey pictures in the order tools/small.py writes them. The player shows 16x6, so each of its 12 bytes covers two rows.
// A write costs LAMBDA; a wrong pixel costs how far its grey is from the middle. For one byte the best plan is a shortest path over its
// 256 values (Viterbi), and it is exact. The figures are always dark on the sky, so in the film's dark scenes it is the light part
// that is drawn. Changing from one to the other complements what the twelve bytes mean and costs nothing, but it is done only where
// the edge of the film's own frame turns light or dark (a shortest path again, EDGE pixels' worth a frame), and never twice within
// GAP frames. Swapping the two halves' addresses mirrors the picture (two writes): with the cost up to and from every frame known,
// the gain of a swap at any frame is exact too, so they are put in best first.
// OUT: 12 bytes a frame (what should be seen, 1 = light), then a byte a frame (bit 0: the change happens here, bit 1: mirrored here).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint8_t u8; enum{N=12,R=6,GAP=45,EDGE=30};
static int nf,ops=2; static u8*gray,*ev; static float*tab,*F,*B; static float lam;
#define AT(a,t,i) ((a)+((long)(t)*N+(i))*256)
// event e at frame t: what cell i shows at t is cell src(i) of t-1, complemented if e&1
static int src(int e,int i){return e&2?(i+R)%N:i;}
static void fwd(void){ for(int i=0;i<N;i++){float*a=AT(F,0,i);for(int b=0;b<256;b++)a[b]=tab[i*256+b]+(b?lam:0);}
 for(int t=1;t<nf;t++)for(int i=0;i<N;i++){float*p=AT(F,t-1,src(ev[t],i)),*a=AT(F,t,i),*q=AT(tab,t,i),m=1e30;for(int b=0;b<256;b++)if(p[b]<m)m=p[b];m+=lam;
  if(ev[t]&1)for(int b=0;b<256;b++){float x=p[255-b];a[b]=q[b]+(x<m?x:m);}else for(int b=0;b<256;b++)a[b]=q[b]+(p[b]<m?p[b]:m);} }
static void bwd(void){ for(int i=0;i<N;i++)memcpy(AT(B,nf-1,i),AT(tab,nf-1,i),1024);
 for(int t=nf-2;t>=0;t--)for(int i=0;i<N;i++){int s=src(ev[t+1],i);float*n=AT(B,t+1,i),*a=AT(B,t,s),*q=AT(tab,t,s),m=1e30;for(int b=0;b<256;b++)if(n[b]<m)m=n[b];m+=lam;
  if(ev[t+1]&1)for(int b=0;b<256;b++){float x=n[255-b];a[b]=q[b]+(x<m?x:m);}else for(int b=0;b<256;b++)a[b]=q[b]+(n[b]<m?n[b]:m);} }
// total if the event at t were e instead
static float with(int t,int e){float s=0;for(int i=0;i<N;i++){float*p=AT(F,t-1,src(e,i)),*n=AT(B,t,i),mp=1e30,mn=1e30,j=1e30;for(int b=0;b<256;b++){if(p[b]<mp)mp=p[b];if(n[b]<mn)mn=n[b];}
  if(e&1)for(int b=0;b<256;b++){float x=p[255-b]+n[b];if(x<j)j=x;}else for(int b=0;b<256;b++){float x=p[b]+n[b];if(x<j)j=x;} s+=j<mp+mn+lam?j:mp+mn+lam;} return s+lam*2*!!(e&2);}
int main(int c,char**v){if(c<4)return 2;lam=atof(v[2]);FILE*f=fopen(v[1],"rb");fseek(f,0,SEEK_END);long n=ftell(f);rewind(f);gray=malloc(n);if(fread(gray,1,n,f)!=(size_t)n)return 2;fclose(f);nf=n/192;long sz=4l*256*N*nf;tab=malloc(sz);F=malloc(sz);B=malloc(sz);ev=calloc(nf,1);
 for(int k=0;k<nf;k++)for(int i=0;i<N;i++){float*t=AT(tab,k,i);for(int b=0;b<256;b++){float e=0;for(int z=0;z<2;z++)for(int p=0;p<8;p++){u8*g=gray+((long)k*4*R+i/R*2*R+i%R*2+z)*8;int on=g[p]>=128;if(on!=(b>>p&1))e+=.15f+.85f*(on?g[p]-127:128-g[p])/128.f;}t[b]=e*2;}}
 {// state: colour and how long it has held, up to GAP
  enum{Q=2*(GAP+1)}; float*c0=malloc(4*Q),*c1=malloc(4*Q); short*bk=malloc(2l*Q*nf); for(int q=0;q<Q;q++)c0[q]=q==GAP?0:1e30;
  for(int t=0;t<nf;t++){ float e=0;int n=0;for(int r=0;r<2*R;r++)for(int h=0;h<2;h++)for(int p=0;p<8;p++)if(r==0||r==2*R-1||p==0){n++;e+=gray[((long)t*4*R+h*2*R+r)*8+p]>=128;} e/=n; // p 0 is the outer column on both sides
   for(int q=0;q<Q;q++)c1[q]=1e30;
   for(int q=0;q<Q;q++){int pol=q/(GAP+1),age=q%(GAP+1);float c=c0[q];if(c>1e29)continue;int to=pol*(GAP+1)+(age<GAP?age+1:GAP);if(c<c1[to]){c1[to]=c;bk[(long)t*Q+to]=q;}
    if(age==GAP&&t){to=(1-pol)*(GAP+1);if(c+20<c1[to]){c1[to]=c+20;bk[(long)t*Q+to]=q;}}}
   for(int q=0;q<Q;q++)c1[q]+=2*EDGE*(q>GAP?1-e:e); float*x=c0;c0=c1;c1=x; }
  int q=0;for(int i=1;i<Q;i++)if(c0[i]<c0[q])q=i; for(int t=nf-1;t>0;t--){int f=bk[(long)t*Q+q];if(f/(GAP+1)!=q/(GAP+1))ev[t]=1;q=f;} }
 typedef struct{float g;int t,e;}C;C*cs=malloc(sizeof(C)*nf);
 for(int it=0;it<(ops?14:0);it++){fwd();bwd();int m=0;for(int t=1;t<nf;t++){float cur=with(t,ev[t]),bg=0;int be=-1;for(int e=0;e<4;e++)if(((e^ev[t])&~ops)==0&&e!=ev[t]){float d=cur-with(t,e);if(d>bg+.01f){bg=d;be=e;}}if(be>=0)cs[m++]=(C){bg,t,be};}
  // take the best, well apart, so that they hardly interact
  int took=0;for(;;){int b=-1;for(int i=0;i<m;i++)if(cs[i].g>0&&(b<0||cs[i].g>cs[b].g))b=i;if(b<0)break;int t=cs[b].t,e=cs[b].e;float g=cs[b].g;cs[b].g=0;int ok=g>1;if(!ok)continue;ev[t]=e;took++;for(int i=0;i<m;i++)if(abs(cs[i].t-t)<120)cs[i].g=0;}
  if(!took)break;}
 fwd();
 // back-track
 u8*path=malloc((long)nf*N);u8 cur[N];for(int i=0;i<N;i++){int m=0;float*a=AT(F,nf-1,i);for(int b=1;b<256;b++)if(a[b]<a[m])m=b;cur[i]=m;}
 int w=0;for(int t=nf-1;t>=0;t--){memcpy(path+(long)t*N,cur,N);if(!t){for(int i=0;i<N;i++)w+=cur[i]!=0;break;}u8 pr[N];for(int i=0;i<N;i++){int s=src(ev[t],i);float*p=AT(F,t-1,s);int m=0;for(int b=1;b<256;b++)if(p[b]<p[m])m=b;u8 k=ev[t]&1?~cur[i]:cur[i];if(p[k]<=p[m]+lam)pr[s]=k;else{pr[s]=m;w++;}}memcpy(cur,pr,N);}
 int ni=0,nm=0;for(int t=0;t<nf;t++){ni+=ev[t]&1;nm+=ev[t]>>1;}w+=2*nm;
 long wrong=0;for(int t=0;t<nf;t++)for(int i=0;i<N;i++){for(int z=0;z<2;z++){u8*g=gray+((long)t*4*R+i/R*2*R+i%R*2+z)*8,b=0;for(int q=0;q<8;q++)b|=(g[q]>=128)<<q;wrong+=__builtin_popcount(b^path[(long)t*N+i]);}}
 fprintf(stderr,"plan: %d writes, of which %d mirrors (two each), and %d changes between light and dark; %.2f%% of pixels right\n",w,nm,ni,100*(1-wrong/(nf*192.)));
 {f=fopen(v[3],"wb");fwrite(path,1,(long)nf*N,f);fwrite(ev,1,nf,f);fclose(f);}return 0;}
