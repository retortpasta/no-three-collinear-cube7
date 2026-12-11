// Maximum-weight independent sets for orbit rules of size one, two and three.
// Input is the hypergraph exported by subgroups.py. Orbit weights decrease.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
using Mask=unsigned __int128;
Mask bit(int v){return Mask(1)<<v;}
int first_bit(Mask v){auto lo=uint64_t(v);return lo?__builtin_ctzll(lo):64+__builtin_ctzll(uint64_t(v>>64));}
int count_bits(Mask v){return __builtin_popcountll(uint64_t(v))+__builtin_popcountll(uint64_t(v>>64));}
using namespace std;
struct Optimizer{
    vector<int> weights;vector<vector<pair<int,int>>> triangles;
    int best=0;Mask witness=0;uint64_t nodes=0;
    void search(Mask options,const vector<Mask>& conflict,Mask chosen,int score){
        ++nodes;
        if(score>best){best=score;witness=chosen;}
        int upper=score;
        Mask remaining=options;
        while(remaining){
            Mask clique=remaining;
            upper+=weights[first_bit(clique)];
            while(clique){
                int v=first_bit(clique);
                remaining^=bit(v);
                clique &=remaining&conflict[v];
            }
        }
        if(upper<=best)return;
        int v=0,priority=-1;
        for(Mask s=options;s;s&=s-1){
            int i=first_bit(s);int z=weights[i]*(1+count_bits(options&conflict[i]));
            if(z>priority){priority=z;v=i;}
        }
        auto updated=conflict;
        for(auto [a,b]:triangles[v]){updated[a]|=bit(b);updated[b]|=bit(a);}
        search(options&~(bit(v)|conflict[v]),updated,chosen|bit(v),score+weights[v]);
        search(options&~bit(v),conflict,chosen,score);
    }
};
int main(){
    int n;if(!(cin>>n)||n>127||n<=0)return 2;
    Optimizer s;s.weights.resize(n);s.triangles.resize(n);vector<Mask> conflicts(n);
    for(auto& w:s.weights)cin>>w;
    if(!is_sorted(s.weights.rbegin(),s.weights.rend()))return 2;
    int k;while(cin>>k){
        if(k==2){int i,j;cin>>i>>j;conflicts[i]|=bit(j);conflicts[j]|=bit(i);}
        else if(k==3){int i,j,l;cin>>i>>j>>l;s.triangles[i].push_back({j,l});s.triangles[j].push_back({i,l});s.triangles[l].push_back({i,j});}
        else return 2;
    }
    s.search(bit(n)-1,conflicts,0,0);
    cout<<s.best<<' '<<s.nodes;
    for(int i=0;i<n;++i)if(s.witness&bit(i))cout<<' '<<i;
    cout<<'\n';
}
