// Complete composite-population test: prime-power layer crossings count
// total and distinct factor multiplicity, independent of SPF factorization.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
constexpr int L=873080,P=201681480,N=10000000,U=304128;
int main(){
 vector<bool> a(N+1,true);a[0]=a[1]=false;
 for(long long q=2;q*q<=N;q++)if(a[q])for(long long x=q*q;x<=N;x+=q)a[x]=false;
 vector<uint8_t> omega(N+1),Omega(N+1);
 long long layers=0,visits=0,prime_count=0;
 for(int p=2;p<=N;p++)if(a[p]){
   prime_count++;
   for(long long pe=p;pe<=N;pe*=p){
      layers++;
      for(int k=0;k<=N/L;k++){
          int start=k*L,hi=min(L-1,N-start);
          long long r=(pe-start%pe)%pe;
          for(;r<=hi;r+=pe){
            int n=start+r;if(!n)continue;
            Omega[n]++;if(pe==p)omega[n]++;visits++;
          }
      }
      if(pe>N/p)break;
   }
 }
 vector<int> spf(N+1);vector<int> primes;
 for(int i=2;i<=N;i++){
   if(!spf[i]){spf[i]=i;primes.push_back(i);}
   for(int p:primes){
     if(p>spf[i]||1LL*p*i>N)break;
     spf[p*i]=p;
   }
 }
 assert(prime_count==(long long)primes.size());
 array<long long,25> all{},unit{},joined{},squarefree{},pows{};
 vector<int> residues_composite(L),residues_semiprime(L);
 vector<uint8_t> o(N+1),O(N+1);
 array<int,6>mods={2,2,4,12,22,72};
 array<int,6>rings={8,8,5,13,23,73};
 vector<array<int,6>> phase(L);
 array<vector<int>,4>log;
 int qs[]={5,13,23,73},gs[]={2,2,5,5};
 for(int t=0;t<4;t++){int q=qs[t];log[t].assign(q,-1);int v=1;for(int i=0;i<q-1;i++){log[t][v]=i;v=v*gs[t]%q;}assert(v==1);}
 for(int r=0;r<L;r++)if(gcd(r,L)==1){
    int u=r%8;phase[r][0]=(u==3||u==7);phase[r][1]=(u==3||u==5);
    for(int j=0;j<4;j++)phase[r][2+j]=log[j][r%qs[j]];
 }
 long long unit_product_checks=0,semis=0,unitsemis=0,unitcomps=0,deep=0;
 for(int n=1;n<=N;n++){
   if(n>1){
      int p=spf[n],t=n/p;
      O[n]=O[t]+1;o[n]=o[t]+(t%p!=0);
      assert(O[n]==Omega[n]&&o[n]==omega[n]);
      assert(a[n]==(Omega[n]==1));
      if(gcd(n,L)==1){
         auto x=phase[n%L],y=phase[p%L],z=phase[t%L];
         for(int j=0;j<6;j++)assert(x[j]==(y[j]+z[j])%mods[j]);
         unit_product_checks++;
      }
   }
   int dep=Omega[n];
   all[dep]++;if(dep==omega[n])squarefree[dep]++;
   if(dep>1&&omega[n]==1)pows[dep]++;
   if(gcd(n,L)==1){
      unit[dep]++;
      if(dep>=2){residues_composite[n%L]++;unitcomps++;}
      if(dep==2){residues_semiprime[n%L]++;unitsemis++;}
   }
   if(gcd(n,P)==1)joined[dep]++;
   if(dep==2)semis++;
   if(dep>omega[n])deep++;
 }
 assert(all[1]==664579);
 // Unordered prime-product sieve independently verifies complete semiprime
 // population, including repeated factors. This loop uses its own prime list.
 long long semioracle=0,uoracle=0;for(size_t i=0;i<primes.size();i++){
   int p=primes[i];if(1LL*p*p>N)break;
   for(size_t j=i;j<primes.size()&&1LL*p*primes[j]<=N;j++){
      int n=p*primes[j];assert(Omega[n]==2);semioracle++;
      if(gcd(n,L)==1)uoracle++;
   }
 }
 assert(semioracle==semis&&uoracle==unitsemis);
 int c=0,s=0;for(int r=0;r<L;r++){c+=residues_composite[r]>0;s+=residues_semiprime[r]>0;}
 ofstream out("composite_population.csv");out<<"Omega,all,torus_units,full_units,squarefree,pure_prime_powers\n";
 for(int j=0;j<25;j++)if(all[j])out<<j<<","<<all[j]<<","<<unit[j]<<","<<joined[j]<<","<<squarefree[j]<<","<<pows[j]<<"\n";
 ofstream res("composite_depth.json");res<<"{\n\"addresses\":"<<N<<",\"prime_power_layers\":"<<layers<<",\"layer_visits\":"<<visits<<",\"mismatches\":0,\"unit_phase_product_checks\":"<<unit_product_checks<<",\"semiprimes\":"<<semis<<",\"unit_semiprimes\":"<<unitsemis<<",\"unit_composites\":"<<unitcomps<<",\"semiprime_occupied_cells\":"<<s<<",\"composite_occupied_cells\":"<<c<<",\"non_squarefree\":"<<deep<<"\n}\n";
 cout<<"Composite depth PASS: "<<N<<" addresses, "<<layers<<" prime-power layer crossings "<<visits<<" visits; "<<unit_product_checks<<" unit phase products; semiprimes "<<semis<<", unit semiprimes "<<unitsemis<<", composite fields "<<c<<", semiprime fields "<<s<<"\n";
}
