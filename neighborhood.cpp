// Exhaustive test for a 75-set obtained by deleting at most r old points.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>
using namespace std;
using Point=array<int,3>;
using Mask=unsigned __int128;
struct Edge{Mask both,first,second;};
Mask bit(int n){return Mask(1)<<n;}
int size_of(Mask m){return __builtin_popcountll(uint64_t(m))+__builtin_popcountll(uint64_t(m>>64));}
bool collinear(const Point& a,const Point& b,const Point& c){
    int u[3],v[3];for(int i=0;i<3;++i){u[i]=b[i]-a[i];v[i]=c[i]-a[i];}
    return u[0]*v[1]==u[1]*v[0] && u[0]*v[2]==u[2]*v[0] && u[1]*v[2]==u[2]*v[1];
}
struct Search{
    int radius;
    bool allow_equal;
    vector<Point> original,outside;
    vector<vector<Edge>> blockers;
    vector<vector<Mask>> forced;
    vector<int> added;
    uint64_t nodes=0;
    explicit Search(vector<Point> old,int r,bool equal):radius(r),allow_equal(equal),original(move(old)){
        for(int x=0;x<7;++x)for(int y=0;y<7;++y)for(int z=0;z<7;++z){
            Point q{x,y,z};if(find(original.begin(),original.end(),q)!=original.end())continue;
            vector<Edge> e;
            for(int i=0;i<74;++i)for(int j=0;j<i;++j)if(collinear(q,original[i],original[j]))
                e.push_back({bit(i)|bit(j),bit(i),bit(j)});
            if((int)e.size()<=r){outside.push_back(q);blockers.push_back(move(e));}
        }
        forced.resize(outside.size(),vector<Mask>(outside.size()));
        for(size_t i=0;i<outside.size();++i)for(size_t j=0;j<i;++j){
            Mask m=0;for(int k=0;k<74;++k)if(collinear(outside[i],outside[j],original[k]))m|=bit(k);
            forced[i][j]=forced[j][i]=m;
        }
    }
    struct Choice{int site;Mask compulsory;};
    bool covers(int j,Mask removed,const vector<Edge>& missing,
                const vector<Choice>& next){
        if(j==(int)missing.size())return visit(removed,next);
        return covers(j+1,removed|missing[j].first,missing,next)
             ||covers(j+1,removed|missing[j].second,missing,next);
    }
    bool visit(Mask removed,const vector<Choice>& candidates){
        ++nodes;
        // An inclusion-minimal set of deletions may use fewer than radius sites.
        if(!added.empty() && (int)added.size()>=size_of(removed)+int(!allow_equal)){
            vector<Point> w;for(int i=0;i<74;++i)if(!(removed&bit(i)))w.push_back(original[i]);
            for(int i:added)w.push_back(outside[i]);
            for(auto q:w)cout<<q[0]<<' '<<q[1]<<' '<<q[2]<<'\n';
            return true;
        }
        vector<Choice> viable;
        for(auto c:candidates){
            Mask killed=removed|c.compulsory;
            int n=size_of(killed);
            for(auto e:blockers[c.site])if(!(killed&e.both))++n;
            if(n<=radius)viable.push_back(c);
        }
        for(size_t idx=0;idx<viable.size();++idx){
            // Any completion has at least one more insertion than its final deletions.
            if(added.size()+viable.size()-idx<size_t(size_of(removed)+int(!allow_equal)))break;
            auto c=viable[idx];Mask killed=removed|c.compulsory;
            vector<Edge> missing;
            for(auto e:blockers[c.site])if(!(killed&e.both))missing.push_back(e);
            if(added.size()+viable.size()-idx<size_t(size_of(killed)+int(!allow_equal))+missing.size())continue;
            vector<Choice> next;
            for(size_t l=idx+1;l<viable.size();++l){
                auto z=viable[l];bool ok=true;
                for(int a:added)if(collinear(outside[a],outside[c.site],outside[z.site])){ok=false;break;}
                if(ok)next.push_back({z.site,z.compulsory|forced[c.site][z.site]});
            }
            added.push_back(c.site);
            if(covers(0,killed,missing,next))return true;
            added.pop_back();
        }
        return false;
    }
    bool run(){
        vector<Choice> s;for(int i=0;i<(int)outside.size();++i)s.push_back({i,0});
        stable_sort(s.begin(),s.end(),[&](Choice a,Choice b){return blockers[a.site].size()<blockers[b.site].size();});
        return visit(0,s);
    }
};
int main(int argc,char**argv){
    if(argc<3 || argc>4 || (argc==4 && string(argv[3])!="--allow-equal")){cerr<<"Usage: neighborhood file.txt radius [--allow-equal]\n";return 2;}
    int radius=stoi(argv[2]);if(radius<0||radius>74)return 2;
    ifstream in(argv[1]);vector<Point> old;Point p;
    while(in>>p[0]>>p[1]>>p[2])old.push_back(p);
    if(old.size()!=74)return 2;
    sort(old.begin(),old.end());if(adjacent_find(old.begin(),old.end())!=old.end())return 2;
    for(int i=0;i<74;++i){
        if(any_of(old[i].begin(),old[i].end(),[](int x){return x<0||x>6;}))return 2;
        for(int j=0;j<i;++j)for(int k=0;k<j;++k)if(collinear(old[i],old[j],old[k]))return 2;
    }
    Search s(old,radius,argc==4);
    bool found=s.run();
    cerr<<"radius "<<radius<<", nodes "<<s.nodes<<", target reached "<<(found?"yes":"no")<<"\n";
    return found?10:0;
}
