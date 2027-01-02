// Independent modular q-series, no cone enumeration in this generator.
// Compare coefficientwise with an exact signed lattice count at each coefficient ring.
#include <vector>
#include <array>
#include <fstream>
#include <cassert>
#include <iostream>
#include <string>
constexpr int N=25000; int L=873080;
using V=std::vector<int>;
int add(int a,int b){int r=a+b;return r>=L?r-L:r;}
int sub(int a,int b){int r=a-b;return r<0?r+L:r;}
V stripped(int j) {
 V v(N);
 for(int k=0;;++k) {
  if(j==1&&k==0)continue;
  int start=k*k+(j==2?k:0);
  if(start>=N)break;
  V term(N);
  term[start]=1;
  int lo=j==1?k:k+1, hi=j==0?2*k:j==1?2*k-1:2*k+1;
  for(int a=lo;a<=hi;++a)
   for(int z=start+a;z<N;++z)term[z]=add(term[z],term[z-a]);
  for(int z=start;z<N;++z)v[z]=add(v[z],term[z]);
 }
 V out=v;
 for(int k=1;;++k){
  int a=k*(3*k-1)/2, b=k*(3*k+1)/2;
  if(a>=N)break;
  for(int x=a;x<N;++x)out[x]=k%2?sub(out[x],v[x-a]):add(out[x],v[x-a]);
  for(int x=b;x<N;++x)out[x]=k%2?sub(out[x],v[x-b]):add(out[x],v[x-b]);
 }
 return out;
}
int main(){
 std::ifstream f("cone_first_25000.csv");assert(f);
 std::array<V,3> ref;
 for(int j=0;j<3;++j)ref[j].resize(N);
 for(int i=0;i<N;++i){
  int a,b,c;char comma;f>>a>>comma>>b>>comma>>c;assert(f);
  ref[0][i]=a;ref[1][i]=b;ref[2][i]=c;
 }
 long checks=0;
 const int mods[]={873080,8,5,13,23,73,260,365,584,11960};
 for(int m:mods){
  L=m;
  for(int j=0;j<3;++j){
   V v=stripped(j);
   for(int i=0;i<N;++i){assert(v[i]==(ref[j][i]%m+m)%m);++checks;}
  }
 }
 std::cout<<"{\"direct_series_coefficients\":"<<checks<<",\"coefficient_rings\":10,\"N_per_branch\":"<<N<<"}\n";
}
