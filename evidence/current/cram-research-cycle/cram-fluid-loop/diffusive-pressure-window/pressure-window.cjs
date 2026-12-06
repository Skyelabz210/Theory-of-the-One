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

function absolute([a,b]){
 if (a>=0n) return [a,b];
 if (b<=0n) return [-b,-a];
 return [0n,-a>b?-a:b];
}
const maxInterval=([a,b],[c,d])=>[a>c?a:c,b>d?b:d];
const summary=([a,b])=>({lo:String(a),hi:String(b),display:[Number(a)/Number(B),Number(b)/Number(B)]});
function run(N){
 let [real,lane]=init(N), ref=lane.map(row=>[...row]);
 const h=BigInt(N), t=trig(N), z=roots(N);
 const c=make(N,i=>t[2*i%N][0]), cm=make(N,i=>z[2*i%N][0]);
 const begin=N*N/64, end=N*N/32;
 if(process.argv[2]!=='baseline'){
 const corrected=process.argv[2]==='continuity';
 const alpha=div(corrected?t[2][1]:I(1n),scale(A(I(1n),c[1]),4n*h*h));
 const beta=mod((corrected?z[2][1]:1n)*inv(4n*h*h*(1n+cm[1])));
 for(let i=0;i<N*N;i++){
  const x=Math.floor(i/N),y=i%N;
  real[i][1]=A(real[i][1],mul(alpha,t[2*x%N][1]));
  real[i][2]=A(real[i][2],mul(alpha,t[2*y%N][1]));
  lane[i][1]=mod(lane[i][1]+beta*z[2*x%N][1]);
  lane[i][2]=mod(lane[i][2]+beta*z[2*y%N][1]);
 }
 ref=lane.map(row=>[...row]);
 }
 const cosineSquared=make(N,i=>mul(t[i][0],t[i][0]));
 const sineSquared=make(N,i=>mul(t[i][1],t[i][1]));
 function realRead(f){
  let density=I(0n),stress=I(0n), heldout=I(0n);
  for(let i=0;i<N*N;i++){
   const x=Math.floor(i/N),y=i%N,[r,j,k]=f[i];
   const u2=square(div(j,r)),v2=square(div(k,r));
   density=A(density,mul(sub(r,I(1n)),A(c[x],c[y])));
   stress=A(stress,A(mul(u2,c[x]),mul(v2,c[y])));
   // Independent coefficient via cos(2X)=cos²(X)-sin²(X).
   heldout=A(heldout,A(mul(u2,sub(cosineSquared[x],sineSquared[x])),mul(v2,sub(cosineSquared[y],sineSquared[y]))));
  }
  return [scale(density,1n,48n),scale(stress,-4n,h*h),scale(heldout,-4n,h*h)];
 }
 function laneRead(f, independent){
  let sum=0n;
  for(let i=0;i<N*N;i++){
   const x=Math.floor(i/N),y=i%N,[r,j,k]=f[i],ri=inv(r);
   const cos=(a)=>independent?mod(z[a][0]**2n-z[a][1]**2n):cm[a];
   sum+=mod((j*ri)**2n)*cos(x)+mod((k*ri)**2n)*cos(y);
  }
  return mod(-4n*inv(h*h)*sum);
 }
 function exact(tick){
  return scale(expMinus(scale(square(pi),8n*BigInt(tick),3n*h*h)),1n,64n);
 }
 const maxima=[I(0n),I(0n)], squares=[I(0n),I(0n)], samples=[];
 for(let tick=1;tick<=end;tick++){
  real=stepR(real,N,N===64?grouped:lattice);
  if(N<=32){ lane=stepM(lane,N,grouped); ref=stepM(ref,N,lattice); }
  if(tick<begin)continue;
  if(N<=32&&laneRead(lane,false)!==laneRead(ref,true))throw Error("lane pressure mismatch");
  const readings=realRead(real);
  if(readings[1][1]<readings[2][0]||readings[2][1]<readings[1][0])throw Error("trigonometric identity");
  const errs=readings.slice(0,2).map(x=>sub(x,exact(tick)));
  for(let i=0;i<2;i++){
   maxima[i]=maxInterval(maxima[i],absolute(errs[i]));
   squares[i]=A(squares[i],square(errs[i]));
  }
  samples.push({tick, errors:errs.map(summary),
 vor:tick===begin||tick===end?summary(sub(readR(real,N)[1],analytic(tick===begin?8n:4n)[1])):null});
 }
 return {N, begin, end, samples, maxima:maxima.map(summary),
  meanSquares:squares.map(x=>summary(scale(x,1n,BigInt(samples.length))))};
}
function audit(raw){
 return raw.map(({N,samples})=>{
  const h=BigInt(N);
  const values=samples.map(({tick,errors,vor})=>{
   const parse=({lo,hi})=>[BigInt(lo),BigInt(hi)];
   const p=scale(expMinus(scale(square(pi),8n*BigInt(tick),3n*h*h)),1n,64n);
   const strain=sub(scale(A(parse(errors[1]),p),h*h,64n),p);
   return {err:[parse(errors[0]),strain],vor};
  });
  return [0,1].map(i=>{
   const ls=values.map(a=>a.err[i]);let area=I(0n), peak=I(0n), maxTick=0;
   const abs=([a,b])=>a>=0n?[a,b]:b<=0n?[-b,-a]:[0n,-a>b?-a:b];
   for(let j=0;j<ls.length;j++){
     const [a,b]=abs(ls[j]);if(a>peak[0])maxTick=samples[j].tick;
     peak=[a>peak[0]?a:peak[0],b>peak[1]?b:peak[1]];
     if(j>0)area=A(area,A(A(square(ls[j-1]),mul(ls[j-1],ls[j])),square(ls[j])));
   }
   const integral=scale(area,8n,3n*h*h);
   const as=([lo,hi])=>({lo:String(lo),hi:String(hi),display:[Number(lo)/Number(B),Number(hi)/Number(B)]});
   return {peak:as(peak),maxTick,integral:as(integral),first:as(ls[0]),last:as(ls.at(-1)),vor:[values[0].vor,values.at(-1).vor]};
  });
 });
}

const raw=process.argv.slice(3).map(Number).map(run);
return {raw, audit:audit(raw)};
})(...(process.env.CRAM_SPLIT_PRIME==='second'?[2013265921n,31n]:[998244353n,3n]));
console.log(JSON.stringify(data));

