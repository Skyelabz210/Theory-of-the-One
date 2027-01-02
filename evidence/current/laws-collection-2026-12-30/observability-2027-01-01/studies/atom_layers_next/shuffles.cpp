// Fixed-size, independent, per-sheet random samples; six seed replicates per stage.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
#include <iomanip>
using namespace std;
constexpr int L=873080,U=304128,W=U/64,LO=115,HI=343;
using V=vector<uint64_t>;
struct G{
 vector<long long> hist=vector<long long>(2);long long n=0;
 long long s1=0,s2=0,s11=0,s22=0,s12=0;int previous=-1,last=-1;
 void push(int x){
   if(last>=0){int d=x-last;if((int)hist.size()<=d)hist.resize(d+1);hist[d]++;n++;
      if(previous>=0){s1+=previous;s2+=d;s11+=1LL*previous*previous;s22+=1LL*d*d;s12+=1LL*previous*d;}previous=d;
   }last=x;
 }
 double rho()const{double a=n-1;return (a*s12-(double)s1*s2)/sqrt((a*s11-(double)s1*s1)*(a*s22-(double)s2*s2));}
};
int main(){
 vector<int>r;vector<int>ix(L,-1);for(int a=0;a<L;a++)if(gcd(a,L)==1){ix[a]=r.size();r.push_back(a);}
 vector<int>m(HI-LO);G actual;
 ifstream bit("full_sheet_bitmap.bin",ios::binary);bit.seekg(1LL*LO*W*8);V row(W);
 for(int k=LO;k<HI;k++){
   bit.read((char*)row.data(),W*8);assert(bit);
   for(int j=0;j<W;j++){uint64_t x=row[j];while(x){int c=__builtin_ctzll(x);actual.push(k*L+r[64*j+c]);m[k-LO]++;x&=x-1;}}
 }
 assert(actual.n==10441544);
 cout<<"Actual "<<actual.n<<" gaps, lag-one Pearson "<<actual.rho()<<"\n";
 vector<int>q;for(int p=2;p<=97;p++){bool a=true;for(int j=2;j*j<=p;j++)if(p%j==0){a=false;break;}if(a&&L%p)q.push_back(p);}
 vector<V>A(HI-LO,V(W,~0ULL));int prev=0;
 ofstream out("shuffle_results.csv");out<<"cutoff,seed,gaps,tv,lag1,gap2,gap6\n"<<setprecision(15);
 for(int cut:{0,11,97}){
    for(int p:q)if(prev<p&&p<=cut)for(int k=LO;k<HI;k++){
       int f=(p-(static_cast<long long>(k)*(L%p))%p)%p;
       for(int a=f;a<L;a+=p)if(ix[a]>=0)A[k-LO][ix[a]>>6]&=~(1ULL<<(ix[a]&63));
    }prev=cut;
    vector<G>gs(6);vector<mt19937_64> generators;
    for(int z=0;z<6;z++)generators.emplace_back(0x4352414dULL+z);
    for(int k=LO;k<HI;k++){
       vector<int> eligible;for(int j=0;j<W;j++){uint64_t x=A[k-LO][j];while(x){int c=__builtin_ctzll(x);eligible.push_back(r[64*j+c]);x&=x-1;}}
       int n=eligible.size();
       for(int z=0;z<6;z++){
          int rem=m[k-LO];
          for(int i=0;i<n&&rem;i++)if(uniform_int_distribution<int>(0,n-i-1)(generators[z])<rem){gs[z].push(k*L+eligible[i]);rem--;}
          assert(rem==0);
       }
    }
    for(int z=0;z<6;z++){
       G &g=gs[z];assert(g.n==actual.n);double tv=0;
       for(size_t j=0;j<max(actual.hist.size(),g.hist.size());j++){
          long long a=j<actual.hist.size()?actual.hist[j]:0,b=j<g.hist.size()?g.hist[j]:0;
          tv+=abs(a-b)/(2.0*actual.n);
       }
       out<<cut<<","<<z<<","<<g.n<<","<<tv<<","<<g.rho()<<","<<g.hist[2]<<","<<g.hist[6]<<"\n";
    }
    cerr<<"shuffle cutoff "<<cut<<"\n";
 }
 ofstream gap("actual_gap_counts.csv");gap<<"gap,count\n";for(size_t j=0;j<actual.hist.size();j++)if(actual.hist[j])gap<<j<<","<<actual.hist[j]<<"\n";
}
