// Fixed-size local search. Scores measure excess points on grid lines.
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <vector>
using namespace std;
constexpr int SIDE=7, SITES=343;
using Point=array<int,3>;
int id(Point p){return 49*p[0]+7*p[1]+p[2];}
Point point(int i){return {i/49,(i/7)%7,i%7};}
bool inside(Point p){return all_of(p.begin(),p.end(),[](int x){return x>=0&&x<7;});}
struct Grid {
    vector<vector<int>> lines;
    array<vector<int>,SITES> through;
    Grid(){
        for(int a=0;a<SITES;++a)for(int b=a+1;b<SITES;++b){
            Point p=point(a),q=point(b),d,prev;
            for(int j=0;j<3;++j){d[j]=q[j]-p[j];prev[j]=p[j]-d[j];}
            if(gcd(gcd(abs(d[0]),abs(d[1])),abs(d[2]))!=1 || inside(prev))continue;
            vector<int> line;
            while(inside(p)){line.push_back(id(p));for(int j=0;j<3;++j)p[j]+=d[j];}
            if(line.size()<3)continue;
            for(int i:line)through[i].push_back(lines.size());
            lines.push_back(move(line));
        }
    }
};
struct State{
    const Grid& g; vector<int> occupancy;
    array<int,SITES> loss{},gain{}; array<bool,SITES> used{}; int conflicts=0;
    State(const Grid& grid):g(grid),occupancy(grid.lines.size()){}
    void change(int i,int delta){
        used[i]=delta>0;
        for(int l:g.through[i]){
            int n=occupancy[l],m=n+delta;
            conflicts+=max(0,m-2)-max(0,n-2);
            if((n>=2)!=(m>=2))for(int v:g.lines[l])gain[v]+=delta;
            if((n>=3)!=(m>=3))for(int v:g.lines[l])loss[v]+=delta;
            occupancy[l]=m;
        }
    }
};
int main(int argc,char**argv){
    if(argc!=4){cerr<<"Usage: search initial.txt seed number-of-steps\n";return 2;}
    mt19937 rng(stoul(argv[2]));long steps=stol(argv[3]);Grid g;
    ifstream in(argv[1]);vector<int> seed;Point p;
    while(in>>p[0]>>p[1]>>p[2]){if(!inside(p))return 2;seed.push_back(id(p));}
    sort(seed.begin(),seed.end());
    if(seed.size()!=74||adjacent_find(seed.begin(),seed.end())!=seed.end())return 2;
    vector<int> archive=seed;State s(g);for(int i:seed)s.change(i,1);
    if(s.conflicts)return 2;
    auto coin=[&](int n){return int(rng()%n);};
    auto choose=[&](bool remove,int omit,int noise){
        int best=-1000000,chosen=-1,ties=0;
        for(int i=0;i<SITES;++i)if(s.used[i]==remove && i!=omit){
            int score=remove?s.loss[i]:-s.gain[i];
            if(noise)score=4*score+coin(noise);
            if(score>best){best=score;chosen=i;ties=1;}
            else if(score==best&&coin(++ties)==0)chosen=i;
        } return chosen;
    };
    s.change(choose(false,-1,0),1);
    int best=s.conflicts;int restart_best=best,time_since=0;
    for(long step=0;step<steps;++step){
        if(s.conflicts==0){
            for(int i=0;i<SITES;++i)if(s.used[i]){auto q=point(i);cout<<q[0]<<' '<<q[1]<<' '<<q[2]<<'\n';}
            cerr<<"75 points found after "<<step<<" steps\n";return 0;
        }
        if(s.conflicts<best){best=s.conflicts;cerr<<"minimum excess "<<best<<" at "<<step<<"\n";}
        if(s.conflicts<restart_best){restart_best=s.conflicts;time_since=0;}else ++time_since;
        if(s.conflicts==1 && coin(12)==0){
            int drop=choose(true,-1,0);archive.clear();
            for(int i=0;i<SITES;++i)if(s.used[i]&&i!=drop)archive.push_back(i);
        }
        if(time_since>1400){
            for(int i=0;i<SITES;++i)if(s.used[i])s.change(i,-1);
            for(int i:(coin(5)?archive:seed))s.change(i,1);
            int kick=2+coin(14);
            for(int i=0;i<kick;++i)s.change(choose(true,-1,30),-1);
            for(int i=0;i<=kick;++i)s.change(choose(false,-1,8),1);
            restart_best=s.conflicts;time_since=0;
        }else{
            const bool noisy=coin(10)==0;
            int drop=choose(true,-1,noisy?16:6);
            s.change(drop,-1);
            s.change(choose(false,drop,noisy?12:5),1);
        }
    }
    cerr<<"Budget exhausted: "<<steps<<" steps, minimum line excess "<<best<<"\n";
    return 1;
}
