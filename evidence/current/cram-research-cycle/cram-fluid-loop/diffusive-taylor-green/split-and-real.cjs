const data=((globalPrime,generator)=>{
const B=1n<<260n;
const fl=(n,d)=>n/d-(n<0n&&n%d!==0n?1n:0n);
const ce=(n,d)=>-fl(-n,d);
const I=(n,d=1n)=>[fl(n*B,d),ce(n*B,d)];
const A=([a,b],[c,d])=>[a+c,b+d];
const neg=([a,b])=>[-b,-a];
const sub=(u,v)=>A(u,neg(v));
const scale=([a,b],n,d=1n)=>n<0n?scale([-b,-a],-n,d):[fl(n*a,d),ce(n*b,d)];
function mul([a,b],[c,d]){
 const v=[a*c,a*d,b*c,b*d];
 let lo=v[0],hi=v[0];for(const t of v){if(t<lo)lo=t;if(t>hi)hi=t;}
 return [fl(lo,B),ce(hi,B)];
}
function square([a,b]){
 const q=a*a,r=b*b;
 return [a<=0n&&b>=0n?0n:fl(q<r?q:r,B),ce(q>r?q:r,B)];
}
function div([a,b],[c,d]){
 if(c<=0n)throw Error("density");
 return [fl(a*B,a>=0n?d:c),ce(b*B,b>=0n?c:d)];
}
function isqrt(n){
 if(n<0n)throw Error("root");
 if(n<2n)return n;
 let x=1n<<BigInt(Math.ceil(n.toString(2).length/2));
 for(;;){const y=(x+n/x)/2n;if(y>=x)return x;x=y;}
}
const sqrt=([a,b])=>{const u=isqrt(a*B),v=isqrt(b*B);return [u,v+(v*v===b*B?0n:1n)];};
const make=(n,f)=>Array.from({length:n},(_,i)=>f(i));
const lattice=[];
for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++)for(let c=-1;c<=1;c++){
 const g=a*a+b*b+c*c;if(g<3)lattice.push([a,b,g===0?12n:g===1?2n:1n]);
}
const grouped=[];
for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++){
 grouped.push([a,b,(a===0?4n:1n)*(b===0?4n:1n)]);
}
function trig(N){
 let c=I(0n);
 for(let n=4;n<N;n*=2)c=sqrt(scale(A(I(1n),c),1n,2n));
 const s=sqrt(sub(I(1n),square(c)));
 const list=[[I(1n),I(0n)]];
 for(let i=1;i<N;i++){
  const [x,y]=list.at(-1);
  list.push([sub(mul(x,c),mul(y,s)),A(mul(x,s),mul(y,c))]);
 }
 return list;
}
const p=globalPrime, M=p*p*p;
const mod=(x,m=M)=>(x%m+m)%m;
function pw(x,n,m=M){
 let v=1n;for(;n>0n;n>>=1n,x=x*x%m)if(n&1n)v=v*x%m;return v;
}
function inv(x,m=M){
 let a=mod(x,m),b=m,u=1n,v=0n;
 while(b){const q=a/b;[a,b]=[b,a-q*b];[u,v]=[v,u-q*v];}
 if(a!==1n)throw Error("nonunit");return mod(u,m);
}
function roots(N){
 const n=BigInt(N);
 let z=pw(generator,(p-1n)/n,p);
 const deriv=inv(mod(n*pw(z,n-1n,p),p),p);
 for(let H=p;H<M;H*=p)z=mod(z-H*mod((pw(z,n,H*p)-1n)/H*deriv,p),H*p);
 if(pw(z,n)!==1n||pw(z,n/2n)!==M-1n)throw Error("order");
 const i=pw(z,n/4n), d2=inv(2n), id2=inv(2n*i);
 return make(N,j=>{const a=pw(z,BigInt(j)),b=pw(z,BigInt((N-j)%N));return [mod((a+b)*d2),mod((a-b)*id2)];});
}
function init(N){
 const t=trig(N),z=roots(N),n=BigInt(N),q=4n*n*n;
 const raw=i=>[Math.floor(i/N),i%N];
 return [
  make(N*N,i=>{const [x,y]=raw(i);
   const r=A(I(1n),scale(A(t[(2*x)%N][0],t[(2*y)%N][0]),3n,q));
   return [r,mul(r,scale(mul(t[x][1],t[y][0]),1n,n)),mul(r,scale(mul(t[x][0],t[y][1]),-1n,n))];
  }),
  make(N*N,i=>{const [x,y]=raw(i),r=mod(1n+3n*inv(q)*(z[2*x%N][0]+z[2*y%N][0]));
   return [r,mod(r*z[x][1]*z[y][0]*inv(n)),mod(-r*z[x][0]*z[y][1]*inv(n))];
  })
 ];
}
function stepR(xs,N,stencil){
 const ys=make(N*N,()=>[I(0n),I(0n),I(0n)]);
 for(let i=0;i<N*N;i++){
  const [r,j,k]=xs[i], norm=A(square(j),square(k)), R=scale(r,2n);
  for(const [a,b,w] of stencil){
   const z=A(scale(j,BigInt(a)),scale(k,BigInt(b)));
   const f=scale(A(A(r,scale(z,3n)),div(sub(scale(square(z),9n),scale(norm,3n)),R)),w,36n);
   if(f[0]<=0n)throw Error("population");
   const out=ys[((Math.floor(i/N)+a+N)%N)*N+(i%N+b+N)%N];
   out[0]=A(out[0],f);out[1]=A(out[1],scale(f,BigInt(a)));out[2]=A(out[2],scale(f,BigInt(b)));
  }
 }
 return ys;
}
function stepM(xs,N,stencil){
 const ys=make(N*N,()=>[0n,0n,0n]);
 const d=inv(72n);
 for(let i=0;i<N*N;i++){
  const [r,j,k]=xs[i], rr=inv(r), norm=j*j+k*k;
  for(const [a,b,w] of stencil){
   const z=BigInt(a)*j+BigInt(b)*k;
   const f=mod(d*w*(2n*(r+3n*z)+(9n*z*z-3n*norm)*rr));
   const out=ys[((Math.floor(i/N)+a+N)%N)*N+(i%N+b+N)%N];
   out[0]+=f;out[1]+=BigInt(a)*f;out[2]+=BigInt(b)*f;
  }
 }
 return ys.map(x=>x.map(v=>mod(v)));
}
function atanInv(q){
 let v=I(0n);
 for(let k=0;k<112;k++){const d=BigInt(2*k+1)*q**BigInt(2*k+1);v=A(v,I(k%2?-1n:1n,d));}
 return A(v,[0n,1n]);
}
const pi=sub(scale(atanInv(5n),16n),scale(atanInv(239n),4n));
function expMinus(x){
 let t=I(1n),s=t;
 for(let j=1;j<=96;j++){
  t=scale(mul(t,x),1n,BigInt(j));s=A(s,j%2?neg(t):t);
 }
 return A(s,[-1n,0n]);
}
function analytic(timeDen){
 const a=scale(square(pi),1n,3n*timeDen);
 return [scale(expMinus(a),1n,64n),scale(mul(pi,expMinus(scale(a,1n,2n))),1n,2n)];
}
function readR(f,N){
 const Q=N/4,n=BigInt(N), u=(x,y,i)=>{const s=f[x*N+y];return div(s[i],s[0]);};
 const p=scale(sub(f[0][0],f[Q*N+Q][0]),n*n,192n);
 const vor=scale(sub(sub(u(Q+1,Q,2),u(Q-1,Q,2)),sub(u(Q,Q+1,1),u(Q,Q-1,1))),n*n,16n);
 return [p,vor];
}
function readM(f,N){
 const Q=N/4,n=BigInt(N),u=(x,y,i)=>{const s=f[x*N+y];return mod(s[i]*inv(s[0]));};
 return [mod((f[0][0]-f[Q*N+Q][0])*n*n*inv(192n)),mod((u(Q+1,Q,2)-u(Q-1,Q,2)-u(Q,Q+1,1)+u(Q,Q-1,1))*n*n*inv(16n))].map(String);
}
const number=z=>Number(z)/Number(B);
function run(N, realOnly=false){
 let [real,lane]=init(N), ref=lane.map(x=>[...x]), matches=0, obs=[];
 const cosine=trig(N),n=BigInt(N);
 const profile=make(N*N,i=>A(cosine[(2*Math.floor(i/N))%N][0],cosine[(2*(i%N))%N][0]));
 const project=f=>scale(f.reduce((a,x,i)=>A(a,mul(sub(x[0],I(1n)),profile[i])),I(0n)),1n,48n);
 for(let t=1;t<=N*N/32;t++){
  real=stepR(real,N,realOnly?grouped:lattice);
  if(!realOnly){lane=stepM(lane,N,grouped);
  ref=stepM(ref,N,lattice);
  lane.forEach((x,i)=>x.forEach((z,j)=>{if(z!==ref[i][j])throw Error("modular projection");matches++;}));}
  if(t===N*N/64||t===N*N/32){
   const D=t===N*N/64?8n:4n, a=analytic(D), r=readR(real,N), err=r.map((x,i)=>sub(x,a[i]));
   const [lo,hi]=sub(project(real),a[0]);
   obs.push({D:String(D),real:r.map(x=>x.map(number)),exact:r.map(x=>x.map(String)),errorExact:err.map(x=>x.map(String)),reference:a.map(x=>x.map(number)),error:err.map(x=>x.map(number)),projectedPressureError:[lo,hi].map(number),width:r.map(([a,b])=>number(b-a)),residue:realOnly?null:readM(lane,N),projectedPressureErrorExact:[lo,hi].map(String)});
  }
 }
 return {N,matches,obs};
}
return globalPrime===998244353n?[...[8,16,32].map(N=>run(N)),run(64,true)]:[8,16,32].map(N=>run(N));
})(...(typeof process!=='undefined' && process.argv[2]==='second' ? [2013265921n,31n] : [998244353n,3n]));
console.log(JSON.stringify(data,null,2));
