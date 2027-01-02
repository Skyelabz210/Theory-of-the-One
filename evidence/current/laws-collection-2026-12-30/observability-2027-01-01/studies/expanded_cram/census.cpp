// Complete bounded sieve. Pair counts use the lower member as the address,
// including upper partner beyond a block endpoint.
#include <cassert>
#include <array>
#include <iostream>
#include <vector>
#include <algorithm>
int main(){
 constexpr int N=100000000, S=N+5;
 std::vector<bool> prime(S,true);prime[0]=prime[1]=false;
 for(int i=2;i*i<S;i++)if(prime[i])for(int j=i*i;j<S;j+=i)prime[j]=false;
 std::array<int,1332> cells{};
 std::array<int,37> K{};
 std::array<std::array<int,3>,10> blocks{};
 int twins=0,twins37=0;
 for(int p=5;p<=N;p+=2)if(prime[p]){
    int b=(p-1)/10000000;
    if(p>37){blocks[b][0]++;if(b==0)cells[p%1332]++;}
    if(prime[p+2]){
       blocks[b][1]++;
       if(b==0){twins++;if(p>37)twins37++;int s=(p%37)*((p+2)%37)%37;K[(35-s+37)%37]++;}
    }
    if(prime[p+4])blocks[b][2]++;
 }
 // All twin starts p>3 belong to the K summary; ordinary prime cells exclude p<=37.
 int c=0,lo=100000000,hi=0,klo=100000000,khi=0,kcount=0;
 for(int n:cells)if(n){c++;lo=std::min(lo,n);hi=std::max(hi,n);}
 for(int i=0;i<37;i++)if(K[i]){kcount++;if(i!=36){klo=std::min(klo,K[i]);khi=std::max(khi,K[i]);}}
 assert(blocks[0][0]==664567 && twins==58979 && c==432 && lo==1490 && hi==1595 && kcount==18 && K[36]==1679 && klo==3292 && khi==3464);
 std::array<int,3> tail{};
 std::cout<<"{\n\"blocks\":[";
 for(int b=0;b<10;b++){if(b)std::cout<<",";std::cout<<"["<<blocks[b][0]<<","<<blocks[b][1]<<","<<blocks[b][2]<<"]";if(b)for(int j=0;j<3;j++)tail[j]+=blocks[b][j];}
 assert(tail[0]==5096876&&tail[1]==381332&&tail[2]==381636);
 std::cout<<"],\n\"tail\":["<<tail[0]<<","<<tail[1]<<","<<tail[2]<<"],\n";
 std::cout<<"\"twins\":"<<twins<<",\"twins_p_gt_37\":"<<twins37<<",\"cell_count\":"<<c<<",\"cell_min\":"<<lo<<",\"cell_max\":"<<hi<<",\"K_count\":"<<kcount<<",\"K36\":"<<K[36]<<",\"K_min_except36\":"<<klo<<",\"K_max_except36\":"<<khi<<",\"K_counts\":[";
 for(int i=0;i<37;i++)std::cout<<(i?",":"")<<K[i];std::cout<<"]\n}\n";
}
