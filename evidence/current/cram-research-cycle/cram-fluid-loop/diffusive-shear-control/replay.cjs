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
if(pi[1]*7n>=22n*S)throw Error('rational pi upper bound');
if(44n**3n*192n*7n**2n+44n**5n>=5n*11520n*7n**5n)throw Error('analytic envelope constant');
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
 const source=i=>scale(sum(atom(i),atom(-i)),inv(20n,m));
 const lam=scale(sum(scale(atom(0),4n),sum(atom(1),atom(-1))),inv(6n,m));
 const stencil=a=>arr(N,i=>scale(sum(scale(a[i],4n),sum(a[(i+1)%N],a[(i+N-1)%N])),inv(6n,m)));
 const zeroSum=x=>vectorEq(x.reduce(sum,z),z);
 const shear=x=>scale(sum(x[N/4+1],scale(x[N/4-1],-1n)),BigInt(N)*inv(2n,m));
 return {source,lam,power,prod,stencil,zeroSum,vectorEq,m,shear};
}
const results=[];
for(const N of [8,16,32,64]){
 const mesh=BigInt(N),theta=divNat(mul(rat(2n),pi),mesh),lambda=divNat(add(rat(2n),series(theta,'cos')),3n);
 const ds=mul(rat(mesh,10n),series(theta,'sin')),exactDerivative=divNat(pi,5n);
 const width=4,R=ring(N,11,width),C=ring(N,17,width);
 let a=arr(N,R.source),b=arr(N,C.source),rows=[],checks=0;
 for(let step=1;step<=N*N/16;step++){
  a=R.stencil(a);b=C.stencil(b);
  ok(R.zeroSum(a)&&C.zeroSum(b),'transverse conservation');
  if(step!==N*N/32&&step!==N*N/16)continue;
  const r=R.power(R.lam,step),c=C.power(C.lam,step);
  for(let i=0;i<N;i++){ok(R.vectorEq(a[i],R.prod(r,R.source(i)))&&C.vectorEq(b[i],C.prod(c,C.source(i))),'mode/stream');checks+=2;}
  const pr=R.shear(a),ch=C.shear(b),fault=R.m;
  ok(mod(pr[0]+fault,R.m)===pr[0]&&mod(ch[0]+fault,C.m)!==ch[0],'held-out fault control');
  const timeDen=step===N*N/32?4n:2n;
  const heat=mul(exactDerivative,series(divNat(pp,12n*timeDen),'exp'));
  const discrete=mul(ds,powIR(lambda,step));
  const error=add(heat,neg(discrete));
  ok(error[0]>0n,'error sign');
  // theta<=pi/4; the absolute fluid bound derived in the note is < 5/N² at both times.
  ok(error[1]*mesh*mesh<5n*S,'quadratic error envelope');
  rows.push({step,time:'1/'+timeDen,heat:heat.map(String),discrete:discrete.map(String),error:error.map(String),lane11:pr.map(String),checker17:ch.map(String)});
 }
 // Acoustic control: initialize all groups at equilibrium. At the first
 // collision the nonequilibrium term is zero for any omega, so the
 // fractional initial decay in physical acoustic time 1/N is N*(1-lambda).
 const acousticFirst=mul(rat(mesh,10n),add(rat(1n),neg(lambda)));
 const heatInitial=divNat(pp,120n);
 if(N>=16)ok(2n*acousticFirst[1]<heatInitial[0],'acoustic initial-slope separation');
 results.push({N,width,checks,rows,acousticFirst:acousticFirst.map(String),heatInitial:heatInitial.map(String)});
}
for(let j=1;j<results.length;j++)for(let k=0;k<2;k++){
 const p=results[j-1].rows[k].error.map(BigInt),q=results[j].rows[k].error.map(BigInt);
 ok(3n*q[1]<p[0]&&p[1]<5n*q[0],'observed refinement ratio');
}
console.log(JSON.stringify({intervalDenominator:String(S),results},null,2));
