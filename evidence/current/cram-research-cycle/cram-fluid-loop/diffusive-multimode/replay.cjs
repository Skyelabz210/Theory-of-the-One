'use strict';
const S=1n<<160n;
const floor=(a,b)=>a/b-(a<0n&&a%b!==0n?1n:0n),ceil=(a,b)=>-floor(-a,b);
const rat=(a,b=1n)=>[floor(a*S,b),ceil(a*S,b)];
const add=([a,b],[c,d])=>[a+c,b+d],neg=([a,b])=>[-b,-a];
const mul=([a,b],[c,d])=>{const v=[a*c,a*d,b*c,b*d].sort((x,y)=>x<y?-1:x>y?1:0);return [floor(v[0],S),ceil(v[3],S)];};
const divNat=([a,b],k)=>[floor(a,k),ceil(b,k)];
function series(x,kind,n=40){
 const z=kind==='exp'?x:mul(x,x);
 let t=kind==='sin'?x:rat(1n),s=rat(0n);
 for(let j=0;j<=n;j++){
  s=j%2===0?add(s,t):add(s,neg(t));
  const d=kind==='exp'?j+1:kind==='sin'?(2*j+2)*(2*j+3):(2*j+1)*(2*j+2);
  t=divNat(mul(t,z),BigInt(d));
 }
 return [s[0]-t[1],s[1]+t[1]];
}
function atanInv(k){
 let s=rat(0n),a=k;
 for(let j=0;j<48;j++,a*=k*k){const t=rat(1n,BigInt(2*j+1)*a);s=add(s,j%2?neg(t):t);}
 const err=rat(1n,97n*a)[1];return [s[0]-err,s[1]+err];
}
const pi=add(mul(rat(16n),atanInv(5n)),mul(rat(-4n),atanInv(239n)));
const pp=mul(pi,pi);


function powIR(x,n){let y=rat(1n);for(;n;n>>=1){if(n&1)y=mul(y,x);x=mul(x,x);}return y;}
const ok=(x,s)=>{if(!x)throw Error(s);};
const mod=(x,m)=>(x%m+m)%m;
function inv(a,m){let b=m,x=1n,y=0n;while(b){const q=a/b;[a,b]=[b,a%b];[x,y]=[y,x-q*y];}ok(a===1n,'unit');return mod(x,m);}
const arr=(n,f)=>Array.from({length:n},(_,i)=>f(i));
function ring(N,p,w){
 const d=N/2,m=BigInt(p)**BigInt(w),z=arr(d,()=>0n);
 const atom=i=>{i=((i%N)+N)%N;return arr(d,j=>j===i%d?(i<d?1n:m-1n):0n);};
 const sum=(a,b)=>a.map((v,i)=>mod(v+b[i],m));
 const scale=(a,b)=>a.map(x=>mod(x*b,m));
 const prod=(a,b)=>{const c=z.slice();for(let i=0;i<d;i++)if(a[i])for(let j=0;j<d;j++)if(b[j]){
  const k=i+j;c[k%d]+=k<d?a[i]*b[j]:-a[i]*b[j];
 }return c.map(x=>mod(x,m));};
 const power=(a,n)=>{let y=atom(0);for(;n;n>>=1){if(n&1)y=prod(y,a);a=prod(a,a);}return y;};
 const vectorEq=(a,b)=>a.every((v,i)=>v===b[i]);
 const source=(i,k,b)=>scale(sum(atom(k*i),atom(-k*i)),inv(BigInt(2*b),m));
 const lam=k=>scale(sum(scale(atom(0),4n),sum(atom(k),atom(-k))),inv(6n,m));
 const stencil=a=>arr(N,i=>scale(sum(scale(a[i],4n),sum(a[(i+1)%N],a[(i+N-1)%N])),inv(6n,m)));
 const zeroSum=x=>vectorEq(x.reduce(sum,z),z);
 const shear=x=>scale(sum(x[N/4+1],scale(x[N/4-1],-1n)),BigInt(N)*inv(2n,m));
 return {sum,source,lam,power,prod,stencil,zeroSum,vectorEq,m,shear};
}

const modes=[[1,10],[3,100],[9,1000]], alias=[[1,10],[3,100],[1,1000]];
const fold=(k,N)=>{let r=k%N;return r>N/2?r-N:r;};
const addN=(a,b)=>[a[0]+b[0],a[1]+b[1]];
const absBound=([a,b])=>[a<0n?-a:a,b<0n?-b:b].reduce((x,y)=>x>y?x:y);
const norm=([a,b])=>a>=0n?[a,b]:b<=0n?[-b,-a]:[0n,absBound([a,b])];
const pi2=mul(rat(2n),pi);
const powerExp=z=>powIR(series(divNat(z,64n),'exp'),64);
const phaseSign=k=>k%4===1?1n:-1n;
const heat=(k,d,time)=>mul(mul(rat(BigInt(k)*phaseSign(k),BigInt(d)),pi2),powerExp(divNat(mul(pp,rat(BigInt(k*k))),12n*time)));
const absI=([a,b])=>norm([a,b]);
const nonnegativeCut=([a,b])=>[a<0n?0n:a,b];
function scored(k,d,N,n,time){
 const r=fold(k,N),v=BigInt(Math.abs(r)),theta=divNat(mul(pi2,rat(v)),BigInt(N));
 const sn=series(theta,'sin'),cs=series(theta,'cos'),lam=divNat(add(rat(2n),cs),3n);
 ok(theta[0]>=0n&&theta[1]<4n*S,'alternating trigonometric range');
 const phase=phaseSign(k),weight=rat(BigInt(N)*phase*(r<0?-1n:1n),BigInt(d));
 const vPresent=mul(mul(weight,sn),powIR(lam,n)); const vHeat=heat(k,d,time);
 // For a resolved mode, exploit damping in the telescoping difference.
 // For a folded mode, use the amplitude bound at the *folded* frequency.
 let bound;
 if(r===k){
  const y=divNat(mul(theta,theta),6n),rate=powerExp(y),end=rate[1]>lam[1]?rate[1]:lam[1];
  const gain=powIR([0n,end],n-1),phaseError=divNat(mul(mul(theta,theta),theta),6n);
  const timeError=mul(mul(rat(BigInt(n),72n),powIR(theta,4)),gain);
  bound=mul(rat(BigInt(N),BigInt(d)),add(mul(phaseError,powIR(lam,n)),mul(theta,timeError)))[1];
 }else{
  bound=absI(vPresent)[1]+absI(vHeat)[1];
 }
 const gap=addN(vHeat,neg(vPresent));
 ok(absBound(gap)<=bound,'per-mode convergence or alias term');
 return {present:vPresent,continuous:vHeat,bound,r};
}
const results=[];
for(const N of [8,16,32,64]){
 const width=4,R=ring(N,11,width),C=ring(N,17,width);
 const packet=(L,i,parts=modes)=>parts.map(([k,d])=>L.source(i,k,d)).reduce(L.sum);
 let a=arr(N,i=>packet(R,i)),b=arr(N,i=>packet(C,i)),rows=[],checks=0;
 let real=arr(N,i=>modes.map(([k,d])=>divNat(series(divNat(mul(pi2,rat(BigInt(Math.abs(fold(k*i,N))))),BigInt(N)),'cos'),BigInt(d))).reduce(addN));
 const aliases=(L,target)=>target.every((z,i)=>L.vectorEq(z,packet(L,i,alias)));
 ok(aliases(R,a)===(N===8)&&aliases(C,b)===(N===8),'cross-grid source alias');
 for(let step=1;step<=N*N/16;step++){
  a=R.stencil(a);b=C.stencil(b);
  real=arr(N,i=>divNat(addN(mul(real[i],rat(4n)),addN(real[(i+1)%N],real[(i+N-1)%N])),6n));
  ok(R.zeroSum(a)&&C.zeroSum(b),'transverse conservation');
  if(step!==N*N/32&&step!==N*N/16)continue;
  const spectral=(L,xs)=>{const amp=modes.map(([k])=>L.power(L.lam(k),step));
   return xs.every((z,i)=>L.vectorEq(z,modes.map(([k,d],j)=>L.prod(amp[j],L.source(i,k,d))).reduce(L.sum)));};
  ok(spectral(R,a)&&spectral(C,b),'independent mode/stream');
  checks+=2*N;
  const p=R.shear(a),c=C.shear(b);
  ok(mod(p[0]+R.m,R.m)===p[0]&&mod(c[0]+R.m,C.m)!==c[0],'held-out injection');
  const time=step===N*N/32?4n:2n;
  const details=modes.map(([k,d])=>scored(k,d,N,step,time));
  const hp=details.map(x=>x.continuous).reduce(addN),dp=details.map(x=>x.present).reduce(addN);
  const directMagnitude=mul(rat(BigInt(N),2n),addN(real[N/4-1],neg(real[N/4+1])));
  ok(directMagnitude[0]<=dp[1]&&dp[0]<=directMagnitude[1],'independent real stencil');
  ok((directMagnitude[1]-directMagnitude[0])*10n**40n<S,'direct real stencil interval width');
  const aliasHeat=alias.map(([k,d])=>heat(k,d,time)).reduce(addN), aliasDifference=addN(aliasHeat,neg(hp));
  ok(aliasDifference[0]>0n,'real alias must separate');
  const error=addN(hp,neg(dp)), budget=details.reduce((x,t)=>x+t.bound,0n);
  ok(absBound(error)<budget,'total budget');
  rows.push({time:'1/'+time,step,folded:details.map(x=>x.r),heatMagnitude:hp.map(String),discreteMagnitude:dp.map(String),directStencilMagnitude:directMagnitude.map(String),signedError:error.map(String),signedAliasDifference:aliasDifference.map(String),worstCaseAliasFloor:N===8?String(aliasDifference[0]/2n):null,modeBudget:details.map(x=>String(x.bound)),budget:String(budget),lane11:p.map(String),checker17:c.map(String)});
 }
 results.push({N,width,checks,aliasAtSource:N===8,rows});
}
for(let i=1;i<results.length;i++)for(let j=0;j<2;j++){
 const L=results[i-1].rows[j].signedError.map(BigInt),R=results[i].rows[j].signedError.map(BigInt);
 ok(R[0]>0n&&3n*R[1]<L[0]&&L[1]<5n*R[0],'observed refinement ratio');
}
for(let j=0;j<2;j++)ok(absBound(results[3].rows[j].signedError.map(BigInt))*1000000n<(j?602n:396n)*S,'fine error');
console.log(JSON.stringify({intervalDenominator:String(S),modes,alias,results},null,2));
