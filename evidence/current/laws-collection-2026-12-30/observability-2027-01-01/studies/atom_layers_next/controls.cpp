// Same prime events, alternate composite layouts. Tests factor support rather than magnitude.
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
constexpr int L=873080,U=304128,W=U/64,LO=115,HI=343,START=LO*L,END=HI*L;
using V=vector<uint64_t>;
int main(){
 vector<int> r;for(int a=0;a<L;a++)if(gcd(a,L)==1)r.push_back(a);
 assert(r.size()==U);
 vector<int> primes;
 ifstream bit("full_sheet_bitmap.bin",ios::binary);bit.seekg(1LL*LO*W*8);
 V row(W);
 for(int k=LO;k<HI;k++){
   bit.read((char*)row.data(),W*8);assert(bit);
   for(int j=0;j<W;j++){uint64_t x=row[j];while(x){int c=__builtin_ctzll(x);primes.push_back(k*L+r[64*j+c]);x&=x-1;}}
 }
 assert(primes.size()==10441545);
 const vector<int> C={L,L/4,2*L,L/13*11,L/23*7,L/5*3,30030};
 ofstream out("control_moduli.csv");out<<"period,sheets,units,lag,observed,expected,ratio\n"<<setprecision(15);
 for(int c:C){
    int lo=(START+c-1)/c,hi=END/c,K=hi-lo;
    vector<int> ix(c,-1);int u=0;for(int a=0;a<c;a++)if(gcd(a,c)==1)ix[a]=u++;
    int w=(u+63)/64;
    vector<V>A(K,V(w));vector<int>m(K);
    for(int p:primes){
       int k=p/c-lo;if(k<0||k>=K)continue;
       int j=ix[p%c];assert(j>=0);A[k][j>>6]|=1ULL<<(j&63);m[k]++;
    }
    for(int d=1;d<=40;d++){
       long long v=0;long double e=0;
       for(int k=0;k+d<K;k++){
          for(int j=0;j<w;j++)v+=__builtin_popcountll(A[k][j]&A[k+d][j]);
          e+=(long double)m[k]*m[k+d]/u;
       }
       out<<c<<","<<K<<","<<u<<","<<d<<","<<v<<","<<(double)e<<","<<(double)(v/e)<<"\n";
    }
    cerr<<"control "<<c<<" "<<u<<" unit addresses, "<<K<<" sheets\n";
 }
}
