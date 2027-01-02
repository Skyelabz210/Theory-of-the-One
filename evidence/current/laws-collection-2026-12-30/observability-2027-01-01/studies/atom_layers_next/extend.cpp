// Independent sieve extension and exact conditional recurrence on packed ring sheets.
// C++17, typical peak RAM <200 MB. Integer source/loop counters are oracle only.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
#include <array>
#include <iomanip>
using namespace std;
constexpr int L=873080,N=300000000,U=304128,W=U/64,K=N/L;
using V=vector<uint64_t>;
struct Window {const char* name;int lo,hi,maxlag;};
int main(){
 vector<bool> E(N+1,true);E[0]=E[1]=false;
 for(long long p=2;p*p<=N;p++)if(E[p])for(long long n=p*p;n<=N;n+=p)E[n]=false;
 array<long long,3> pc{};
 vector<int> r,ix(L,-1);
 for(int j=0;j<L;j++)if(gcd(j,L)==1){ix[j]=r.size();r.push_back(j);}
 assert(r.size()==U);
 vector<int> q;
 for(int p=2;p*p<=N;p++){
   bool ok=true;for(int d=2;d*d<=p;d++)if(p%d==0){ok=false;break;}
   if(ok&&L%p)q.push_back(p);
 }
 vector<V> bits(K,V(W));
 vector<int> counts(K);
 long long tests=0,visits=0,unit_hits=0;
 array<long long,3> unit{};
 ofstream sh("sheets.csv");sh<<"sheet,start,end,count\n";
 for(int k=0;k<=K;k++){
   int start=k*L,end=min(N,start+L-1),lim=end-start;
   V G(W,~uint64_t(0));
   // independently compute the sheet-line origin, then mark native ring offsets.
   for(int p:q){
       int f=(p-(static_cast<long long>(k)*(L%p))%p)%p;
       for(int a=f;a<=lim;a+=p)if(ix[a]>=0){
         if(k==0&&a==p)continue;
         G[ix[a]>>6]&=~(1ULL<<(ix[a]&63));visits++;
       }
   }
   if(k==0)G[ix[1]>>6]&=~(1ULL<<(ix[1]&63));
   int c=0;
   for(int a=0;a<=lim;a++){
      int n=start+a;bool g=ix[a]>=0;
      bool prime=g?((G[ix[a]>>6]>>(ix[a]&63))&1):(n==2||n==5||n==13||n==23||n==73);
      assert(prime==E[n]);tests++;
      if(prime&&n>0){pc[(n-1)/100000000]++;if(g){unit[(n-1)/100000000]++;c++;unit_hits++;}}
   }
   if(k<K){bits[k]=G;counts[k]=c;}
   sh<<k<<","<<start<<","<<end<<","<<c<<"\n";
   if(k%50==0)cerr<<"sheets "<<k<<" checked "<<tests<<"\n";
 }
 assert(tests==300000001 && pc[0]==5761455);
 cout<<"Independent comparison "<<tests<<" addresses, zero mismatches, crossing visits "<<visits<<"\n";
 cout<<"Prime counts by 100m: "<<pc[0]<<" "<<pc[1]<<" "<<pc[2]<<"; "<<pc[0]+pc[1]+pc[2]<<" total\n";
 cout<<"Full sheets "<<K<<" partial "<<N%L<<" unit hits "<<unit_hits<<"\n";
 ofstream b("full_sheet_bitmap.bin",ios::binary);
 for(auto &v:bits)b.write((char*)v.data(),W*8);
 b.close();
 // Complete sheets only: no partial block / holdout contamination.
 vector<Window> windows={{"first100m",0,100000000/L,40},
   {"next100m",(100000000+L-1)/L,200000000/L,40},
   {"third100m",(200000000+L-1)/L,300000000/L,40},
   {"holdout_wide",(100000000+L-1)/L,K,200}};
 // Cache actual pair counts; packed popcount is exact. Cross-sheet Pearson uses
 // marginal counts for each pair of sheets (full candidate set).
 vector<vector<int>> O(201,vector<int>(K));
 for(int d=1;d<=200;d++)for(int k=0;k+d<K;k++){
    int t=0;for(int j=0;j<W;j++)t+=__builtin_popcountll(bits[k][j]&bits[k+d][j]);O[d][k]=t;
 }
 vector<V> mask(K,V(W,~uint64_t(0)));
 vector<int> ms(K,U);
 vector<long double> rates(K);
 ofstream out("lag_results.csv");out<<"window,cutoff,lag,observed,expected,ratio,raw_pearson\n"<<setprecision(15);
 ofstream vr("variance.csv");vr<<"window,cutoff,hits,eligible,mse,expected_variance,ratio\n"<<setprecision(15);
 int prev=0;
 for(int cutoff:{0,3,11,37,97,127,199,257}){
    for(int p:q)if(prev<p&&p<=cutoff)for(int k=0;k<K;k++){
        int f=(p-(static_cast<long long>(k)*(L%p))%p)%p;
        for(int a=f;a<L;a+=p)if(ix[a]>=0){
           if(k==0&&a==p)continue;
           mask[k][ix[a]>>6]&=~(1ULL<<(ix[a]&63));
        }
    }
    prev=cutoff;
    for(int k=0;k<K;k++){int n=0;for(int j=0;j<W;j++){assert(!(bits[k][j]&~mask[k][j]));n+=__builtin_popcountll(mask[k][j]);}
       ms[k]=n;rates[k]=((long double)counts[k])/n;
    }
    for(auto win:windows){
       if(win.maxlag==40&&cutoff>97)continue;
       if(win.maxlag==200&&cutoff!=0&&cutoff!=11&&cutoff!=97&&cutoff!=127&&cutoff!=199&&cutoff!=257)continue;
       long long h=0,allowed=0;for(int k=win.lo;k<win.hi;k++){h+=counts[k];allowed+=ms[k];}
       vector<int> observed(U);
       vector<double> mean(U),variance(U);
       for(int k=win.lo;k<win.hi;k++){
          double p=rates[k],v=p*(1-p);
          for(int j=0;j<W;j++){
              uint64_t x=bits[k][j],z=mask[k][j];
              while(x){int a=__builtin_ctzll(x);observed[64*j+a]++;x&=x-1;}
              while(z){int a=__builtin_ctzll(z);mean[64*j+a]+=p;variance[64*j+a]+=v;z&=z-1;}
          }
       }
       long double v=0,mse=0;
       for(int a=0;a<U;a++){v+=variance[a];mse+=(observed[a]-mean[a])*(observed[a]-mean[a]);}
       vr<<win.name<<","<<cutoff<<","<<h<<","<<allowed<<","<<(double)(mse/U)<<","<<(double)(v/U)<<","<<(double)(mse/v)<<"\n";
       for(int d=1;d<=win.maxlag;d++){
           long long obs=0,m1=0,m2=0;long double exp=0;
           long long n=1LL*(win.hi-win.lo-d)*U;
           for(int k=win.lo;k+d<win.hi;k++){
              obs+=O[d][k];m1+=counts[k];m2+=counts[k+d];
              int overlap=U;
              if(cutoff){overlap=0;for(int j=0;j<W;j++)overlap+=__builtin_popcountll(mask[k][j]&mask[k+d][j]);}
              exp+=(long double)overlap*rates[k]*rates[k+d];
           }
           long double a=(long double)m1/n,c=(long double)m2/n;
           double rho=((long double)obs/n-a*c)/sqrt(a*(1-a)*c*(1-c));
           out<<win.name<<","<<cutoff<<","<<d<<","<<obs<<","<<(double)exp<<","<<(double)(obs/exp)<<","<<rho<<"\n";
       }
       cerr<<"done "<<win.name<<" cutoff "<<cutoff<<"\n";
    }
 }
 ofstream summary("census.json");
 summary<<"{\n\"addresses\":"<<tests<<",\"mismatches\":0,\"prime_counts\":["<<pc[0]<<","<<pc[1]<<","<<pc[2]<<"],\"unit_prime_counts\":["<<unit[0]<<","<<unit[1]<<","<<unit[2]<<"],\"full_sheets\":"<<K<<",\"line_visits\":"<<visits<<"\n}\n";
}
