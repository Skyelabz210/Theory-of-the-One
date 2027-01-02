// Disjoint validation window 300,000,001..600,000,000; same predeclared diagnostic.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cmath>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
#include <iomanip>
using namespace std;
constexpr int L=873080,F=300000001,N=600000000,U=304128,W=U/64,B=(F+L-1)/L,K=N/L-B;
using V=vector<uint64_t>;
int main(){
 vector<bool>E(N-F+1,true),small(25000,true);small[0]=small[1]=false;
 for(int p=2;p*p<(int)small.size();p++)if(small[p])for(int i=p*p;i<(int)small.size();i+=p)small[i]=false;
 for(int p=2;p*p<=N;p++)if(small[p]){
   long long a=max(1LL*p*p,1LL*((F+p-1)/p)*p);
   for(;a<=N;a+=p)E[a-F]=false;
 }
 vector<int> q,ix(L,-1);int u=0;for(int a=0;a<L;a++)if(gcd(a,L)==1)ix[a]=u++;
 assert(u==U);
 for(int p=2;p*p<=N;p++){bool prime=true;for(int d=2;d*d<=p;d++)if(p%d==0){prime=false;break;}if(prime&&L%p)q.push_back(p);}
 vector<V> P(K,V(W));vector<int> m(K);
 long long hits=0,checks=0;
 for(int k=F/L;k<=N/L;k++){
    int start=k*L,lo=max(0,F-start),hi=min(L-1,N-start);V A(W,~0ULL);
    for(int p:q){int a=(p-(static_cast<long long>(k)*(L%p))%p)%p;for(;a<=hi;a+=p)if(ix[a]>=0)A[ix[a]>>6]&=~(1ULL<<(ix[a]&63));}
    int c=0;
    for(int a=lo;a<=hi;a++){
       bool v=ix[a]>=0&&((A[ix[a]>>6]>>(ix[a]&63))&1);
       assert(v==E[start+a-F]);hits+=v;c+=v;checks++;
    }
    if(B<=k&&k<B+K){P[k-B]=A;m[k-B]=c;}
    if(k%50==0)cerr<<"replicate sheet "<<k<<" checked "<<checks<<"\n";
 }
 assert(checks==N-F+1);
 cout<<"Replicate: "<<checks<<" addresses, zero mismatches; prime hits "<<hits<<"; full sheets "<<K<<" beginning "<<B<<"\n";
 ofstream f("replicate_bitmap.bin",ios::binary);for(auto &v:P)f.write((char*)v.data(),W*8);
} 
