// Exact integer overlap terms for prime and composite winding lags.
// 0..686 complete sheets, except sheet 343 crossing the old split boundary.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
#include <set>
#include <map>
#include <array>
using namespace std;
constexpr int L=873080,U=304128,W=U/64,K=687;
using V=vector<uint64_t>;
using T=map<uint64_t,uint64_t>; // denominator -> summed numerator
template<class X> void put(ofstream& f,X x){f.write(reinterpret_cast<const char*>(&x),sizeof(x));}
int main(){
 vector<int> ix(L,-1);int n=0;for(int a=0;a<L;a++)if(gcd(a,L)==1)ix[a]=n++;
 assert(n==U);
 vector<V> B(K,V(W));ifstream f("../atom_layers_next/full_sheet_bitmap.bin",ios::binary),g("replicate_bitmap.bin",ios::binary);
 for(int k=0;k<343;k++)f.read((char*)B[k].data(),W*8);
 for(int k=344;k<K;k++)g.read((char*)B[k].data(),W*8);
 assert(f&&g);
 vector<int> m(K);for(int k=0;k<K;k++)for(uint64_t x:B[k])m[k]+=__builtin_popcountll(x);
 set<int> lag;for(int d=1;d<=200;d++)lag.insert(d);
 vector<int> Q;
 for(int q=2;q<=257;q++){bool prime=true;for(int i=2;i*i<=q;i++)if(q%i==0){prime=false;break;}if(prime){if(L%q)Q.push_back(q);
   if(q>=3&&q<=199)for(int a:{2,3,5,7})if(a*q<=600&&gcd(a,q)==1)lag.insert(a*q);
   if(q*q<=600)lag.insert(q*q);
 }}
 for(int d=1;d<=512;d*=2)lag.insert(d);
 vector<int> ds(lag.begin(),lag.end());vector<vector<int>> obs(ds.size(),vector<int>(K));
 for(size_t i=0;i<ds.size();i++){int d=ds[i];for(int k=0;k+d<K;k++){
   if(k==343||k+d==343)continue;
   int v=0;for(int j=0;j<W;j++)v+=__builtin_popcountll(B[k][j]&B[k+d][j]);obs[i][k]=v;
 }}
 vector<V> mask(K,V(W,~0ULL));int prev=0;ofstream out("exact_lag_terms.bin",ios::binary);
 long long rows=0;
 for(int cut:{0,11,97,127,199,257}){
   for(int q:Q)if(prev<q&&q<=cut)for(int k=0;k<K;k++){
      int a=(q-(static_cast<long long>(k)*(L%q))%q)%q;
      for(;a<L;a+=q)if(ix[a]>=0){
        if(k==0&&a==q)continue;
        mask[k][ix[a]>>6]&=~(1ULL<<(ix[a]&63));
      }
   }
   prev=cut;vector<uint64_t>M(K);
   for(int k=0;k<K;k++)for(int j=0;j<W;j++){assert(!(B[k][j]&~mask[k][j]));M[k]+=__builtin_popcountll(mask[k][j]);}
   for(size_t i=0;i<ds.size();i++){
      int d=ds[i];array<T,3> terms;array<uint64_t,3> hits{};
      for(int k=0;k+d<K;k++){
        if(k==343||k+d==343)continue;
        uint64_t x=U;
        if(cut){x=0;for(int j=0;j<W;j++)x+=__builtin_popcountll(mask[k][j]&mask[k+d][j]);}
        uint64_t den=M[k]*M[k+d],num=x*uint64_t(m[k])*m[k+d];
        terms[2][den]+=num;hits[2]+=obs[i][k];
        if(d<=200) {
          int w=k>=115&&k+d<343?0:k>=344?1:-1;
          if(w>=0){terms[w][den]+=num;hits[w]+=obs[i][k];}
        }
      }
      for(int w=0;w<3;w++)if(!terms[w].empty()){
         put(out,uint32_t(cut));put(out,uint32_t(d));put(out,uint32_t(w));put(out,uint32_t(terms[w].size()));put(out,hits[w]);
         for(auto [den,num]:terms[w]){put(out,den);put(out,num);}rows++;
      }
   }
   cerr<<"exact cutoff "<<cut<<" rows "<<rows<<"\n";
 }
 cout<<ds.size()<<" lags; "<<rows<<" integer expectation rows\n";
}
