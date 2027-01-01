/* Wave law with a shell multiple c(x) that varies from site to site, in whole numbers only (record section 26.5's beam).
   phi(x,K) = (1/4)(four neighbours at K-c) + phi(x,K-c) - phi(x,K-2c). Stored: phi(K) 4^floor(K/cs), cs the smallest multiple on the grid, 512-bit two's complement.
   stdin: NX NY cs KEND nscreens screens.. ; then NX*NY multiples ; then XS WB npulse pulse.. (64-bit whole numbers)
   stdout: for every screen and every n = floor(K/cs): sum phi^2 and sum y phi^2 in hex (scaled 16^n). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define L 8
typedef uint64_t u; typedef unsigned __int128 uu;
static inline void add(u*a,const u*b){uu c=0;for(int i=0;i<L;i++){c+=(uu)a[i]+b[i];a[i]=(u)c;c>>=64;}}
static inline void sub(u*a,const u*b){uu c=1;for(int i=0;i<L;i++){c+=(uu)a[i]+~b[i];a[i]=(u)c;c>>=64;}}
static inline void shl(u*r,const u*a,int s){int w=s>>6,b=s&63;for(int i=L-1;i>=0;i--){u v=i>=w?a[i-w]<<b:0;if(b&&i>w)v|=a[i-w-1]>>(64-b);r[i]=v;}}
static int guard(const u*a){u t=a[L-1];return (t>>58)!=0&&(t>>58)!=63;}
int main(){int NX,NY,c0,KEND,ns;if(scanf("%d%d%d%d%d",&NX,&NY,&c0,&KEND,&ns)!=5)return 2;int sc[8];for(int i=0;i<ns;i++)if(scanf("%d",sc+i)!=1)return 2;
 int S=NX*NY;int*c=malloc(S*sizeof(int));int cm=0;for(int i=0;i<S;i++){if(scanf("%d",c+i)!=1)return 2;if(c[i]>cm)cm=c[i];}
 int XS,WB,np;if(scanf("%d%d%d",&XS,&WB,&np)!=3)return 2;long long*p=malloc(np*8);for(int i=0;i<np;i++)if(scanf("%lld",p+i)!=1)return 2;
 int T=2*cm+1;u*h=calloc((size_t)T*S*L,8);int nmax=KEND/c0;int over=0;
 u*acc=calloc((size_t)ns*(nmax+1)*2*20,8); /* 20 limbs, two's complement for the signed one */
 for(int K=1;K<=KEND;K++){u*n=h+(size_t)(K%T)*S*L;int nK=K/c0;
  for(int x=0;x<NX;x++)for(int y=0;y<NY;y++){int i=x*NY+y,cc=c[i];u r[L]={0},t[L];
   if(K>cc){u*a=h+(size_t)((K-cc)%T)*S*L;int d=nK-(K-cc)/c0;u nb[L]={0};
    if(x)add(nb,a+(i-NY)*L);if(x<NX-1)add(nb,a+(i+NY)*L);if(y)add(nb,a+(i-1)*L);if(y<NY-1)add(nb,a+(i+1)*L);
    shl(t,nb,2*d-2);add(r,t);shl(t,a+i*L,2*d);add(r,t);}
   if(K>2*cc){u*a=h+(size_t)((K-2*cc)%T)*S*L;int d=nK-(K-2*cc)/c0;shl(t,a+i*L,2*d);sub(r,t);}
   if(K<=np&&x==XS&&y>=NY/2-WB&&y<=NY/2+WB){u q[L]={0};long long v=p[K-1];q[0]=(u)v;for(int j=1;j<L;j++)q[j]=v<0?~0ull:0;shl(t,q,2*nK);add(r,t);}
   over|=guard(r);memcpy(n+i*L,r,L*8);}
  for(int s=0;s<ns;s++)for(int y=0;y<NY;y++){u*v=n+((size_t)sc[s]*NY+y)*L;u m[L];memcpy(m,v,L*8);if(m[L-1]>>63){u z[L]={0};sub(z,m);memcpy(m,z,L*8);}
   u sq[17]={0};for(int i=0;i<L;i++){uu cy=0;for(int j=0;j<L;j++){cy+=(uu)m[i]*m[j]+sq[i+j];sq[i+j]=(u)cy;cy>>=64;}sq[i+L]+=(u)cy;}
   u*A=acc+(((size_t)s*(nmax+1)+nK)*2)*20;uu cy=0;for(int i=0;i<20;i++){cy+=(uu)A[i]+(i<17?sq[i]:0);A[i]=(u)cy;cy>>=64;}
   int w=y-NY/2;u aw=w<0?-w:w;u ws[20]={0};cy=0;for(int i=0;i<17;i++){cy+=(uu)sq[i]*aw;ws[i]=(u)cy;cy>>=64;}
   u*B=A+20;if(w>=0){cy=0;for(int i=0;i<20;i++){cy+=(uu)B[i]+ws[i];B[i]=(u)cy;cy>>=64;}}else{cy=1;for(int i=0;i<20;i++){cy+=(uu)B[i]+~ws[i];B[i]=(u)cy;cy>>=64;}}}}
 printf("%d %d\n",over,nmax);for(int s=0;s<ns;s++)for(int n=0;n<=nmax;n++){for(int k=0;k<2;k++){u*A=acc+(((size_t)s*(nmax+1)+n)*2+k)*20;for(int i=19;i>=0;i--)printf("%016llx",(unsigned long long)A[i]);printf(k?"\n":" ");}}
 return 0;}
