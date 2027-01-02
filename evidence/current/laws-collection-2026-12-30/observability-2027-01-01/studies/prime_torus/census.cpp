// Independent ordinary sieve vs four-ring winding-line sieve.
// All source counters, divisions, and prime lists here are finite test oracles.
// Line engine: q-specific residue increment, no source reconstruction at each mark.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
constexpr int L=873080,N=100000000,S=N/L+1;
struct Gaps {
 vector<long long> raw=vector<long long>(2),rank=vector<long long>(2);
 long long count=0, sum=0, sum2=0, lastgap=0, cp=0, prevsum=0, nextsum=0, prev2=0,next2=0;
 int last=-1,lastindex=-1;
 void push(int n,int j){
   if(last>=0){int g=n-last,h=j-lastindex;
     if((int)raw.size()<=g)raw.resize(g+1);
     if((int)rank.size()<=h)rank.resize(h+1);
     raw[g]++;rank[h]++;count++;sum+=g;sum2+=1LL*g*g;
     if(count>1){cp+=lastgap*g;prevsum+=lastgap;nextsum+=g;prev2+=lastgap*lastgap;next2+=g*g;}
     lastgap=g;
   }last=n;lastindex=j;
 }
 void write(ofstream& f,const char* type){
   for(size_t i=1;i<raw.size();i++)if(raw[i])f<<type<<",raw,"<<i<<","<<raw[i]<<"\n";
   for(size_t i=1;i<rank.size();i++)if(rank[i])f<<type<<",wheel,"<<i<<","<<rank[i]<<"\n";
   double a=count-1;
   cout<<type<<" gaps "<<count<<" mean "<<double(sum)/count<<" max "<<raw.size()-1
   <<" lag1 "<<(a*cp-prevsum*nextsum)/sqrt((a*prev2-prevsum*prevsum)*(a*next2-nextsum*nextsum))<<"\n";
 }
};
int main(){
 vector<bool> oracle(N+1,true);oracle[0]=oracle[1]=false;
 for(long long p=2;p*p<=N;p++) if(oracle[p]) for(long long v=p*p;v<=N;v+=p) oracle[v]=false;
 vector<int> pos,ix(L,-1);
 for(int r=0;r<L;r++) if(gcd(r,L)==1){ix[r]=pos.size();pos.push_back(r);}
 int U=pos.size();assert(U==304128);
 vector<int> q, phase, inc;
 for(int p=2;p*p<=N;p++){
   bool trial=true; for(int d=2;d*d<=p;d++) if(p%d==0){trial=false;break;}
   if(trial&&L%p){q.push_back(p);phase.push_back(0);inc.push_back((p-L%p)%p);}
 }
 vector<int> counts(L),evenodd[2]={vector<int>(L),vector<int>(L)};
 vector<int> pc(S),wc(S),mc(S),sc(S),rc(S),sr(S),nc(S);
 long long nprime=0,ncandidate=0,njoin=0,marked=0,checks=0,one=0;
 long long reject_wheel=0,reject_join=0;
 long long cumulative=0;
 ofstream sheets("sheets.csv");sheets<<"sheet,start,end,wheel_candidates,join_candidates,primes,join_primes,actual_density_ppm\n";
 ofstream blocks("blocks.csv");blocks<<"start,end,primes,wheel,join\n";
 array<long long,10> bp{},bw{},bj{};
 Gaps actual,null4,nulljoin;
 mt19937_64 rng(0x4352414d);
 ofstream sample("prime_pair_samples.csv");sample<<"lower,upper,gap,lower_residue,upper_residue\n";
 int old=-1;
 ofstream bitmap("full_sheet_bitmap.bin",ios::binary);
 int rank4=0; int wj=0;
 long long collisions=0;array<int,7> first7{}; array<int,37> first37{};
 for(int k=0;k<S;k++){
   int start=k*L,end=min(N,start+L-1),lim=end-start;
   int length=upper_bound(pos.begin(),pos.end(),lim)-pos.begin();
   vector<bool> good(length,true);
   for(size_t a=0;a<q.size();a++){
     int p=q[a];
     for(int r=phase[a];r<=lim;r+=p)if(ix[r]>=0){
       if(k==0&&r==p)continue; // retain the line's prime origin
       good[ix[r]]=false;marked++;
     }
     phase[a]+=inc[a];if(phase[a]>=p)phase[a]-=p;
   }
   if(k==0) good[ix[1]]=false;
   vector<unsigned char> bits((U+7)/8,0);
   vector<int> joinpositions;
   int primecount=0,joinprimecount=0;
   for(int j=0;j<length;j++){
     int r=pos[j],n=start+r;
     bool is=oracle[n];assert(good[j]==is);checks++;
     bool j_ok=n%3&&n%7&&n%11;
     nprime+=is;ncandidate++;njoin+=j_ok;primecount+=is;joinprimecount+=is&&j_ok;
     bw[(n-1)/10000000]++;bj[(n-1)/10000000]+=j_ok;
     if(j_ok)joinpositions.push_back(j);
     if(is){
       bits[j/8]|=1u<<(j%8);
       counts[r]++;if(k<S-1)evenodd[k%2][r]++;
       bp[(n-1)/10000000]++;actual.push(n,rank4+j);
       if(old>=0&&n<=100000&&n-old>=30)sample<<old<<","<<n<<","<<n-old<<","<<old%L<<","<<r<<"\n";
       old=n;
       if(r==97){if(n%7&&!first7[n%7])first7[n%7]=n;if(n%37&&!first37[n%37])first37[n%37]=n;}
     }
   }
   // Exact size, uniform sample without replacement of the candidates for this sheet.
   // Rank in the four-ring wheel is used for both controls.
   int remaining=primecount;
   for(int j=0;j<length;j++)if(remaining&&uniform_int_distribution<int>(0,length-j-1)(rng)<remaining){null4.push(start+pos[j],rank4+j);remaining--;}
   assert(remaining==0);
   remaining=joinprimecount;
   for(int a=0;a<(int)joinpositions.size();a++)if(remaining&&uniform_int_distribution<int>(0,joinpositions.size()-a-1)(rng)<remaining){
     int j=joinpositions[a];nulljoin.push(start+pos[j],rank4+j);remaining--;
   }
   assert(!remaining);
   if(k<S-1) bitmap.write(reinterpret_cast<const char*>(bits.data()),bits.size());
   rank4+=length;
   sheets<<k<<","<<start<<","<<end<<","<<length<<","<<joinpositions.size()<<","<<primecount<<","<<joinprimecount<<","<<1000000LL*primecount/length<<"\n";
 }
 // Verify the wheel-rejected portion of the universe too.
 for(int n=0;n<=N;n++){
   bool w=ix[n%L]>=0;
   if(!w){assert(oracle[n]==(n==2||n==5||n==13||n==23||n==73));reject_wheel++;}
 }
 assert(nprime+5==5761455);
 assert(checks+reject_wheel==N+1);
 for(int k=0;k<10;k++)blocks<<k*10000000+1<<","<<(k+1)*10000000<<","<<bp[k]+(k==0?5:0)<<","<<bw[k]<<","<<bj[k]<<"\n";
 ofstream cells("cells.csv");cells<<"r,count,even_full_sheets,odd_full_sheets\n";
 for(int r:pos)cells<<r<<","<<counts[r]<<","<<evenodd[0][r]<<","<<evenodd[1][r]<<"\n";
 ofstream gaps("gaps.csv");gaps<<"type,coord,gap,count\n";
 actual.write(gaps,"actual");null4.write(gaps,"wheel_null");nulljoin.write(gaps,"join_null");
 cout<<"Prime total "<<nprime+5<<"; ring candidates "<<ncandidate<<"; joint candidates "<<njoin<<"; marked visits "<<marked<<"; checked all "<<checks+reject_wheel<<"\n";
 cout<<"r=97: prime residues mod7";for(int p:first7)cout<<" "<<p;cout<<"\n";
 cout<<"r=97: prime residues mod37";for(int p:first37)cout<<" "<<p;cout<<"\n";
}
