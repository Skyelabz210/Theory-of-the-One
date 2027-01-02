// Higher-order recurrence: product-of-local-survivor geometry, held-out sheets only.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
#include <iomanip>
using namespace std;
constexpr int L=873080,U=304128,W=U/64,K=343,LO=115;
using V=vector<uint64_t>;
int main(){
 vector<V> B(K,V(W));ifstream f("full_sheet_bitmap.bin",ios::binary);for(auto &v:B)f.read((char*)v.data(),W*8);assert(f);
 vector<int> ix(L,-1);int n=0;for(int a=0;a<L;a++)if(gcd(a,L)==1)ix[a]=n++;
 assert(n==U);
 vector<int> m(K);
 for(int k=0;k<K;k++)for(auto z:B[k])m[k]+=__builtin_popcountll(z);
 vector<vector<int>> patterns;
 for(int e=2;e<=20;e++)for(int d=1;d<e;d++)patterns.push_back({0,d,e});
 // 4-way recurrence patterns, including mod3 covering and noncovering.
 for(int e=3;e<=12;e++)for(int d=1;d<e;d++)for(int h=d+1;h<e;h++)patterns.push_back({0,d,h,e});
 // Higher-k obstruction: spaced progressions (q=3,7,11).
 for(auto specs:vector<pair<int,int>>{{3,1},{3,2},{3,3},{7,3},{7,6},{11,21},{7,21},{4,3},{5,3}}){
   vector<int> t;for(int i=0;i<specs.first;i++)t.push_back(i*specs.second);if(find(patterns.begin(),patterns.end(),t)==patterns.end())patterns.push_back(t);
 }
 vector<long long> O(patterns.size());
 for(size_t i=0;i<patterns.size();i++)for(int k=LO;k+patterns[i].back()<K;k++)for(int j=0;j<W;j++){
    uint64_t z=~0ULL;for(int d:patterns[i])z&=B[k+d][j];O[i]+=__builtin_popcountll(z);
 }
 vector<V> A(K,V(W,~uint64_t(0)));vector<int> q;
 for(int p=2;p<=257;p++){bool prime=true;for(int a=2;a*a<=p;a++)if(p%a==0){prime=false;break;}if(prime&&L%p)q.push_back(p);}
 ofstream out("higher_order.csv");out<<"cutoff,offsets,order,observed,expected,ratio,obstructing_prime\n"<<setprecision(15);
 int prev=0;
 for(int cutoff:{0,3,11,37,97,199,257}){
   for(int p:q)if(prev<p&&p<=cutoff)for(int k=LO;k<K;k++){
      int r0=(p-(static_cast<long long>(k)*(L%p))%p)%p;
      for(int a=r0;a<L;a+=p)if(ix[a]>=0)A[k][ix[a]>>6]&=~(1ULL<<(ix[a]&63));
   }
   prev=cutoff;vector<long double> rate(K);
   for(int k=LO;k<K;k++){int cnt=0;for(int j=0;j<W;j++){assert(!(B[k][j]&~A[k][j]));cnt+=__builtin_popcountll(A[k][j]);}rate[k]=(long double)m[k]/cnt;}
   for(size_t i=0;i<patterns.size();i++){
      auto &D=patterns[i];long double E=0;
      int obstruct=0;
      for(int p:q){if(p>(int)D.size())break;vector<bool> hit(p,false);for(int d:D)hit[d%p]=true;if(count(hit.begin(),hit.end(),true)==p){obstruct=p;break;}}
      if(obstruct)assert(O[i]==0);
      for(int k=LO;k+D.back()<K;k++){
         long double p=1;for(int d:D)p*=rate[k+d];
         int inter=U;
         if(cutoff){inter=0;for(int j=0;j<W;j++){uint64_t z=~0ULL;for(int d:D)z&=A[k+d][j];inter+=__builtin_popcountll(z);}}
         E+=inter*p;
      }
      out<<cutoff<<",\"";for(size_t z=0;z<D.size();z++){if(z)out<<" ";out<<D[z];}
      out<<"\","<<D.size()<<","<<O[i]<<","<<(double)E<<",";if(E)out<<(double)(O[i]/E);out<<","<<obstruct<<"\n";
   }
   cerr<<"higher order "<<patterns.size()<<" patterns cutoff "<<cutoff<<"\n";
 }
}
