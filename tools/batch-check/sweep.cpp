// Independent backward interval checker. Internal order is speed, gear,
// tach, phase, clutch. The Go implementation uses a different state order,
// prunes by a speed ceiling and extends intervals in the opposite direction.
#include <algorithm>
#include <string>
#include <cstring>
#include <cstdint>
#include <iostream>
#include <utility>
using namespace std;
namespace {
constexpr int states = 256 * 5 * 32 * 8 * 2, target = 24832;
struct State {
    int speed, gear, tach, phase, clutch;
    int id() const { return ((((speed*5+gear)*32+tach)*8+phase)*2+clutch); }
    int next(int action) const {
        int drive = clutch ? 0 : gear;
        int interval = drive < 2 ? 1 : 1 << (drive-1);
        int frame = (phase+1)%8;
        int rev = tach;
        if (frame % interval == 0) {
            int change = drive ? 1 : 3;
            rev = max(0, rev + ((action&1) ? change : -change));
        }
        if (rev >= 32) return states;
        int ceiling = rev * interval + (rev >= 20 ? interval / 2 : 0);
        int velocity = speed;
        if (drive) {
            if (speed < ceiling) velocity += 2;
            if (speed > ceiling) --velocity;
            if (ceiling - speed >= 16) --rev;
        }
        int pedal = action >> 1;
        int shift = clutch && !pedal && gear < 4;
        return State{velocity,gear+shift,rev,frame,pedal}.id();
    }
};
alignas(64) int edges[states][4];
void setup(){
    for(int i=0;i<states;i++){
        State s{i/2560,(i/512)%5,(i/16)%32,(i/2)%8,i%2};
        for(int a=0;a<4;a++) edges[i][a] = s.next(a);
    }
}
}
#include <cassert>
#include <vector>
#include <cstdio>
struct Node {
    uint16_t prefix, speed, future;
    int destination[4];
};
static vector<Node> layer[168];
static bool answers[2][167][168][16];
void generate(){
    setup();
    // Signed -1 denotes an unreachable exact-turn state. Distances saturated
    // at target are sufficient, though no prefix through turn 166 wins.
    vector<int16_t> prefix(size_t(167)*states,-1);
    fill_n(prefix.begin(),512,0);
    for(int t=0;t<166;++t){
        auto f=prefix.data()+size_t(t)*states;
        for(int s=0;s<states;s++){
            if(f[s]<0) continue;
            int add=f[s]+s/2560;
            assert(add<target);
            for(int d:edges[s])if(d<states)f[states+d]=max<int>(f[states+d],add);
        }
    }
    // At a fixed turn/state, arbitrary prefix and suffix can be spliced.
    // Retain every edge on which even one winning path can exist. All
    // discarded edges lose even with unrestricted optimal continuation.
    vector<uint16_t> next(states+1),row(states+1);
    vector<int> id(states+1),ids(states+1);
    for(auto &v:layer) v.push_back({}); // 0 has no future, including blow
    size_t widest=1,total=0;
    for(int t=166;t>=0;t--){
        auto f=prefix.data()+size_t(t)*states;
        for(int s=0;s<states;s++){
            const int speed=s/2560;
            int best=0;
            for(int d:edges[s])best=max<int>(best,next[d]);
            row[s]=speed+best;
            ids[s]=0;
            if(f[s]<0||f[s]+row[s]<target)continue;
            ids[s]=layer[t].size();
            Node item{uint16_t(f[s]),uint16_t(speed),row[s],{}};
            for(int a=0;a<4;a++){
                int d=edges[s][a];
                if(f[s]+speed+next[d]<target)continue;
                if(t<166)assert(id[d]>0);
                item.destination[a]=t==166 ? int(d!=states) : id[d];
            }
            layer[t].push_back(item);
        }
        widest=max(widest,layer[t].size());total+=layer[t].size()-1;
        swap(ids,id);swap(next,row);
    }
    fprintf(stderr,"live states %zu, widest %zu\n",total,widest-1);
    // Zero is the dead destination. At the final turn only, reaching it
    // by blowing the engine still earns speed under Rules.run.
    vector<int> opt(widest),prev(widest);
    opt[0]=prev[0]=-1;
    for(int survive=0;survive<=1;survive++)
    for(int hi=167;hi>0;--hi)for(int mask=1;mask<=15;++mask){
        if(hi==167)opt[1]=0;
        for(size_t i=1;i<layer[hi].size();++i)opt[i]=layer[hi][i].future;
        for(int lo=hi-1;lo>=0;--lo){
            bool hit=false;
            for(size_t i=1;i<layer[lo].size();++i){
                const Node &item=layer[lo][i];
                int best=lo==166 && !survive ? 0 : -1;
                for(int a=0;a<4;a++)if(mask>>a&1)
                    best=max(best,opt[item.destination[a]]);
                prev[i]=best<0 ? -1 : item.speed+best;
                hit|=item.prefix+prev[i]>=target;
            }
            if(!hit)break; // longer restricted intervals cannot help
            answers[survive][lo][hi][mask]=true;
            swap(prev,opt);
        }
    }
    for(int l=0;l<167;l++)for(int h=l+1;h<=167;h++)for(int m=1;m<=15;m++)
        printf("%d %d %d %d %d\n",l,h,m,answers[0][l][h][m],answers[1][l][h][m]);
}

// Verify every witness using the independent transition function. Require
// all queries in order, exactly once, including every negative result.
bool check(FILE *oracle) {
    int n=0;
    for(int l=0;l<167;l++)for(int h=l+1;h<=167;h++)for(int m=1;m<=15;m++) {
        int lo,hi,mask,ok,alive;
        if(fscanf(oracle,"%d%d%d%d%d",&lo,&hi,&mask,&ok,&alive)!=5 ||
           lo!=l || hi!=h || mask!=m || (alive && !ok))return false;
        int a,b,c,d;
        if(scanf("%d%d%d%d",&a,&b,&c,&d)!=4 || a!=l || b!=h || c!=m || d!=ok)return false;
        if(!ok)continue;
        char keys[169];
        if(!alive) {
            if(scanf("%168s",keys)!=1 || strcmp(keys,"no-survivor"))return false;
            continue;
        }
        int phase,tach,clutch,claimed;
        if(scanf("%d%d%d%d%168s",&phase,&tach,&clutch,&claimed,keys)!=5 ||
            strlen(keys)!=167 || unsigned(phase)>=8 || unsigned(tach)>=32 ||
            unsigned(clutch)>=2)return false;
        State car{0,0,tach,phase,clutch};
        int distance=0;
        for(int i=0;i<167;i++){
            int action=keys[i]-'0';
            if(unsigned(action)>=4 || (l<=i && i<h && !(m>>action&1)))return false;
            distance+=car.speed;
            int id=car.next(action);
            if(id==states)return false;
            car={id/2560,(id/512)%5,(id/16)%32,(id/2)%8,id%2};
        }
        if(distance<target || distance!=claimed)return false;
        ++n;
    }
    char extra;
    if(scanf(" %c",&extra)!=EOF || fscanf(oracle," %c",&extra)!=EOF)return false;
    printf("%d surviving tapes verified\n",n);
    return true;
}

int main(int argc,char**argv) {
    if(argc==1) { generate(); return 0; }
    if(argc!=2)return 2;
    FILE *oracle=fopen(argv[1],"r");
    if(!oracle)return 2;
    bool ok=check(oracle);
    fclose(oracle);
    return ok ? 0 : 1;
}
