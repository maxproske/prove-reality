// ring N W < notes > plan: where each note of the song should sit in a ring of N bytes of RAM, so that the fewest are sent.
// The player goes to the next slot by itself; starting a note anywhere else is one write (the pointer), and a slot that
// does not hold the note yet is another. Beam search, W states wide; among equals, those whose ring is needed soonest come first.
// notes: bytes. Plan: a byte a note, its slot. The first thing put in a slot is free: it comes with the program.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint8_t u8; enum{M=32,AHEAD=96}; typedef struct{u8 r[M];int8_t p;int c,h,from;}S;   // 255: nothing yet
static int N; static int cmp(const void*a,const void*b){const S*x=a,*y=b;int d=x->c*64-x->h-(y->c*64-y->h);return d?d:memcmp(x,y,M+1);}
int main(int c,char**v){ N=atoi(v[1]);int W=atoi(v[2]);static u8 s[65536];int n=fread(s,1,sizeof s,stdin); S*b=calloc(W,sizeof(S)),*x=malloc(sizeof(S)*W*(M+1)); int nb=1; memset(b[0].r,255,M); b[0].p=-1;
 int8_t*slot=malloc((size_t)n*W); int*from=malloc(sizeof(int)*(size_t)n*W);
 for(int i=0;i<n;i++){ int near[256]; for(int k=0;k<256;k++)near[k]=0; for(int j=i+AHEAD<n?i+AHEAD:n-1;j>i;j--)near[s[j]]=AHEAD-(j-i);
  int m=0; for(int k=0;k<nb;k++)for(int q=0;q<N;q++){ S*o=b+k; int e=o->r[q]; if(e!=s[i]&&e!=255&&q==o->p)continue;
    S z=*o; z.c+=(q!=o->p+1&&o->p>=0)+(e!=s[i]&&e!=255); z.r[q]=s[i]; z.p=q; z.from=k; z.h=0; u8 seen[256]={0}; for(int t=0;t<N;t++){int y=z.r[t];if(y!=255&&!seen[y]){seen[y]=1;z.h+=near[y];}else if(y==255)z.h+=60;} z.h=z.h*63/(AHEAD*N);
    for(int t=0;t+1<N&&0;t++){} x[m++]=z; }
  qsort(x,m,sizeof(S),cmp); nb=0; for(int k=0;k<m&&nb<W;k++){ if(k&&!memcmp(x+k,x+k-1,M+1))continue; b[nb]=x[k]; slot[(size_t)i*W+nb]=x[k].p; from[(size_t)i*W+nb]=x[k].from; nb++; } }
 int k=0; for(int i=1;i<nb;i++)if(b[i].c<b[k].c)k=i; fprintf(stderr,"%d\n",b[k].c); u8*o=malloc(n); for(int i=n-1;i>=0;i--){o[i]=slot[(size_t)i*W+k];k=from[(size_t)i*W+k];} fwrite(o,1,n,stdout); return 0; }
