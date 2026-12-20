
const assert=require("node:assert/strict"), b=10000n,H=256;
const m=(x,p)=>(x%p+p)%p, abs=x=>x<0n?-x:x;
function gcd(a,b){a=abs(a);while(b!==0n)[a,b]=[b,a%b];return a;}
function R(a,b=1n){assert(b>0n);const g=gcd(a,b);return [a/g,b/g];}
const plus=([a,b],[c,d])=>R(a*d+b*c,b*d),times=([a,b],[c,d])=>R(a*c,b*d),
div=([a,b],[c,d])=>R(a*d,b*c),sub=(x,[a,b])=>plus(x,[-a,b]);
const S=(a,i)=>a[(i+a.length)%a.length];
function ref(u){
 const cs=u.map(([d,j])=>{
  const q=plus(div(sub(d,times(R(3n),j)),R(6n)),div(times(j,j),times(R(2n),plus(R(b),d))));
  return [q,plus(q,j),sub(sub(d,q),plus(q,j))];
 });
 return u.map((_,i)=>{
  const l=S(cs,i-1)[1],r=S(cs,i+1)[0];
  return [plus(plus(l,r),cs[i][2]),sub(l,r)];
 });
}
function inv(x,p){let a=m(x,p),b=p,u=1n,v=0n;while(b!==0n){const q=a/b;[a,b]=[b,a%b];[u,v]=[v,u-q*v];}assert.equal(a,1n);return m(u,p);}
function coeffs(p) {
 const row=Array(H+1).fill(0n),out=row.slice();row[0]=1n;
 for(let n=0;n*n<=H;n++){
  if(n)for(let repeat=0;repeat<2;repeat++)for(let i=n;i<=H;i++)row[i]=m(row[i]-row[i-n],p);
  for(let i=n*n;i<=H;i++)out[i]=m(out[i]+row[i-n*n],p);
 }
 return out;
}
function fixture(n){
 if(n===3)return [1n,-1n,0n].map(d=>[R(d),R(0n)]);
 return Array.from({length:n},(_,i)=>[R(BigInt(2*(n/2-Math.abs(i-n/2))),BigInt(n/2)),R(0n)]);
}

const oracle=[fixture(3)];while(oracle.length<5)oracle.push(ref(oracle.at(-1)));
const decodedR=([a,b],p)=>m(a*inv(b,p),p);
const rr=(c,F,p)=>c.map(x=>decodedR(times(x,R(F)),p));
const v=(a,p)=>a.map(x=>m(x,p));
const terms=(u,i)=>u.map((_,j)=>S(u,j+i));
const gap=(h,p)=>v(h.map((x,i)=>S(h,i-1)-x),p);
function chart(h,J,p){
 const d=gap(h,p), inv2=inv(2n,p);
 const g=J.map((x,i)=>m(x*x*inv(2n*(270000n+d[i]),p),p));
 const h1=h.map((x,i)=>m((x+J[i]+S(J,i+1))*inv2+g[i]-S(g,i+1),p));
 const j1=J.map((x,i)=>m((-x+S(h,i-2))*inv2+S(g,i-1)-S(g,i+1),p));
 return [h1,j1];
}

const p=11n;
function evalStep(x,F,w){
 const P=p**BigInt(w),d=x.map(c=>c[0]),J=x.map(c=>c[1]),rho=d.map(d=>m(b*F+d,P));
 const vp=y=>{let n=0;if(y===0n)return w;while(y%p===0n){y/=p;n++;}return n;};
 const r=rho.map(vp),s=J.map(vp);
 if(r.includes(w))return {stop:"density valuation not observed"};
 const beta=Math.max(0,...r.map((r,i)=>r-2*s[i]));
 const cuts=r.flatMap((r,i)=>[0,2*(r-s[i])-beta,r-s[i]-beta]);
 const loss=Math.max(...cuts), w1=w-loss;
 if(w1<=0)return {stop:"no certified output digit"};
 const Q=p**BigInt(w1),B=p**BigInt(beta);
 const q=d.map((d,i)=>{
  const lin=B*(d-3n*J[i])*inv(6n,Q);
  if(J[i]===0n)return m(lin,Q);
  const j0=J[i]/p**BigInt(s[i]),a0=rho[i]/p**BigInt(r[i]);
  return m(lin+p**BigInt(beta+2*s[i]-r[i])*j0*j0*inv(2n*a0,Q),Q);
 });
 const next=d.map((d,i)=>[m(B*(d+S(J,i-1)-J[i])+S(q,i-1)+S(q,i+1)-2n*q[i],Q),
                         m(B*S(J,i-1)+S(q,i-1)-S(q,i+1),Q)]);
 return {next,F:F*B,w:w1,r,s,beta,loss};
}
function walk(w,horizon=256){
 let F=1n, x=oracle[4].map(c=>rr(c,F,p**BigInt(w))), events=[],states=[];
 for(let t=4;t<=horizon;t++){
  states.push({x,F,w});const y=evalStep(x,F,w);
  if(y.stop)return {events,states,t,why:y.stop};
  if(y.loss||y.beta)events.push([t,y.r,y.s,y.beta,y.loss]);
  x=y.next;F=y.F;w=y.w;
 }
 return {events,states,t:horizon};
}



const p0=11n;
let maxWord=0n, products=0, exactReads=0;
function absorb(a){if(a>maxWord)maxWord=a;if(-a>maxWord)maxWord=-a;return a;}
function constDigits(x,n){
 // Inputs are small signed constants, or scoped single-lane setup constants.
 const u=[];for(let i=0;i<n;i++){const r=m(x,p0);u.push(r);x=(x-r)/p0;}return u;
}
function sum(a,b,sgn=1n){
 let carry=0n;return a.map((x,i)=>{const v=absorb(x+sgn*b[i]+carry),r=m(v,p0);carry=(v-r)/p0;return r;});
}
const add=(a,b)=>sum(a,b), subD=(a,b)=>sum(a,b,-1n);
function small(a,k){
 let c=0n;return a.map(x=>{const z=absorb(k*x+c),r=m(z,p0);c=(z-r)/p0;return r;});
}
function mul(a,b){
 products++;const r=[];let carry=0n;
 for(let i=0;i<a.length;i++){
  let u=carry;for(let j=0;j<=i;j++)u+=a[j]*b[i-j];
  absorb(u);const d=m(u,p0);r.push(d);carry=(u-d)/p0;
 }return r;
}
function invD(a){
 assert(a[0]!==0n);
 const u=inv(a[0],p0), b=[u];
 let carry=(a[0]*u-1n)/p0;
 for(let i=1;i<a.length;i++){
  let v=carry;for(let j=1;j<=i;j++)v+=a[j]*b[i-j];
  absorb(v);const r=m(-v*u,p0);b.push(r);
  assert.equal(m(v+a[0]*r,p0),0n);carry=(v+a[0]*r)/p0;
 }return b;
}
const zer=(n)=>Array(n).fill(0n);
const valD=a=>{const t=a.findIndex(x=>x!==0n);return t<0?a.length:t;};
const lift=(a,k,n)=>[...zer(Math.min(k,n)),...a.slice(0,Math.max(n-k,0))]; 
function unit(a,r,n){assert(a.slice(0,r).every(x=>x===0n));exactReads++;assert(a.length>=r+n);return a.slice(r,r+n);}
function output(x,n,e){
 const d=x.map(c=>c[0]), J=x.map(c=>c[1]), B=lift(constDigits(10000n,n),e,n);
 const rho=d.map(v=>add(v,B)),r=rho.map(valD),s=J.map(valD);
 if(r.includes(n))return {stop:"density valuation outside live source width"};
 const beta=Math.max(0,...r.map((r,i)=>r-2*s[i]));
 const loss=Math.max(0,...r.flatMap((r,i)=>[2*(r-s[i])-beta,r-s[i]-beta])), N=n-loss;
 if(N<=0)return {stop:"no live target digits after guard"};
 const i6=invD(constDigits(6n,N)),i2=invD(constDigits(2n,N));
 const pres=d.map((d,i)=>{
  const linear=lift(mul(subD(d.slice(0,N),small(J[i].slice(0,N),3n)),i6),beta,N);
  const h=beta+2*s[i]-r[i];
  if(h>=N||s[i]===n)return linear;
  const m0=N-h;
  const z=unit(J[i],s[i],m0),a=unit(rho[i],r[i],m0);
  const g=mul(mul(mul(z,z),invD(a)),i2.slice(0,m0));
  return add(linear,lift(g,h,N));
 });
 const res=d.map((d,i)=>[add(lift(add(d.slice(0,N),subD(S(J,i-1).slice(0,N),J[i].slice(0,N))),beta,N),
                  subD(add(S(pres,i-1),S(pres,i+1)),small(pres[i],2n))),
            add(lift(S(J,i-1).slice(0,N),beta,N),subD(S(pres,i-1),S(pres,i+1)))]);
 return {x:res,n:N,e:e+beta,beta,loss};
}
// The benchmark packs residues only at an independent audit boundary.
const observe=(a,n)=>a.slice(0,n).reduceRight((u,x)=>u*p0+x,0n);
function execute(start,total,target,visit){
 const i6=invD(constDigits(6n,start)),J=zer(start),d=[1n,-1n,0n].map(d=>constDigits(d,start));
 const q=d.map(d=>mul(d,i6));
 // J_0 is known exactly zero from the fixture. No reciprocal used at t0.
 let y={x:d.map((d,i)=>[add(d,subD(add(S(q,i-1),S(q,i+1)),small(q[i],2n))),subD(S(q,i-1),S(q,i+1))]),n:start,e:0};
 visit(1,y);
 for(let t=1;t<total;t++){
  y=output(y.x,y.n,y.e);
  if(y.stop||y.n<target)return {t:t+1,...y};
  visit(t+1,y);
 }
 return {t:total,...y};
}
// Independent wide modular reference from original source; guard budget
// is computed from the actual declared itinerary, not imported oracle outputs.
let F=1n,w=104,constP=p0**BigInt(w);
const ref0=[1n,-1n,0n].map(x=>m(x,constP)),q0=ref0.map(x=>m(x*inv(6n,constP),constP));
let x0=ref0.map((d,i)=>[m(d+S(q0,i-1)+S(q0,i+1)-2n*q0[i],constP),m(S(q0,i-1)-S(q0,i+1),constP)]);
const refs=[null,[x0,w,F]];
for(let t=1;t<256;t++){
 const y=evalStep(x0,F,w);assert(!y.stop);
 F=y.F;w=y.w;x0=y.next;refs.push([x0,w,F]);
}
const spend=104-w;
const goal=5, least=goal+spend;
let coord=0;
const result=execute(least,256,goal,(t,y)=>{
 const [x,w,F]=refs[t];assert.equal(F,p0**BigInt(y.e));assert(w>=y.n);
 const P=p0**BigInt(y.n);
 assert.deepEqual(y.x.map(c=>c.map(a=>observe(a,a.length))),x.map(c=>c.map(a=>m(a,P))));coord+=6;
});
assert(result.t===256&&!result.stop&&result.n===goal);
const under=execute(least-1,256,goal,()=>{});
assert(under.t<=256&&(under.stop||under.n<goal));
console.log("initial source digits, terminal requested digits, guard allowance:",least,goal,spend);
console.log("wide-oracle coordinate checks; largest arithmetic accumulator; products; certified compatible divisions:",coord,String(maxWord),products,exactReads);
console.log("one digit short first refuses required read at step:",under.t);

function planned(k0){
 const H=256, needs=Array.from({length:H+1},()=>Array.from({length:3},()=>[k0,k0])), tags=[];
 for(let t=H-1;t>=1;t--){
  const [x,w,F]=refs[t],z=evalStep(x,F,w);assert(!z.stop);tags[t]=z;
  const cur=needs[t], out=needs[t+1], gneed=[0,0,0];
  const req=(i,j,k)=>{if(k>cur[i][j])cur[i][j]=k;};
  for(let i=0;i<3;i++){
   const l=(i+2)%3,r=(i+1)%3, K=out[i][0],V=out[i][1];
   req(i,0,K-z.beta);req(l,1,K-z.beta);req(r,1,K-z.beta);
   req(i,1,V-z.beta);req(l,0,V-z.beta);req(r,0,V-z.beta);
   gneed[i]=Math.max(gneed[i],K);gneed[l]=Math.max(gneed[l],K,V);gneed[r]=Math.max(gneed[r],K,V);
  }
  for(let i=0;i<3;i++){
   const r=z.r[i],s=z.s[i], power=z.beta+2*s-r;
   const n=Math.max(1,gneed[i]-power);
   req(i,0,r+n);req(i,1,s+n);
  }
  z.gneed=gneed;
 }
 return {needs,tags};
}
function resolvePlans(plan){
 const {needs,tags}=plan;
 const n1=Math.max(...needs[1].flat());
 let x=execute(n1,1,5,()=>{}).x.map((c,i)=>c.map((u,j)=>u.slice(0,needs[1][i][j])));
 assert(x.every((c,i)=>c.every((u,j)=>u.length===needs[1][i][j])));
 let dig=0,max=0,coords=0,zero=0,e=0;
 function audit(t,x,e){
  const [ref,w,F]=refs[t];assert.equal(F,p0**BigInt(e));
  x.forEach((c,i)=>c.forEach((u,j)=>{assert(w>=u.length);assert.equal(observe(u,u.length),m(ref[i][j],p0**BigInt(u.length)));
   dig+=u.length;max=Math.max(max,u.length);coords++;}));
 }
 for(let t=1;t<=256;t++){
  audit(t,x,e);if(t===256)break;
  const z=tags[t],n=needs[t+1],d=x.map(c=>c[0]), J=x.map(c=>c[1]);
  const rho=d.map(x=>add(x,lift(constDigits(10000n,x.length),e,x.length)));
  assert.deepEqual(rho.map(valD),z.r);assert.deepEqual(J.map(valD),z.s);
  const g=d.map((_,i)=>{
   const {beta}=z,r=z.r[i],s=z.s[i],h=beta+2*s-r,K=z.gneed[i];
   if(h>=K){zero++;return zer(K);}
   const v=K-h,A=unit(rho[i],r,v),B=unit(J[i],s,v);
   return lift(mul(mul(mul(B,B),invD(A)),invD(constDigits(2n,v))),h,K);
  });
  const scalar=(k,beta,v)=>{
   if(k<=beta)return zer(k);
   const n=k-beta;
   return lift(mul(v(n),invD(constDigits(2n,n))),beta,k);
  };
  const res=n.map(([K,V],i)=>{
   const ch=(c,k)=>{
    assert(c.length>=k);return c.slice(0,k);
   };
   const linD=scalar(K,z.beta,n=>add(ch(d[i],n),subD(ch(S(J,i-1),n),ch(S(J,i+1),n))));
   const linJ=scalar(V,z.beta,n=>subD(mul(subD(ch(S(d,i-1),n),ch(S(d,i+1),n)),invD(constDigits(3n,n))),ch(J[i],n)));
   const nonD=subD(add(ch(S(g,i-1),K),ch(S(g,i+1),K)),small(ch(g[i],K),2n));
   const nonJ=subD(ch(S(g,i-1),V),ch(S(g,i+1),V));
   return [add(linD,nonD),add(linJ,nonJ)];
  });
  x=res;e+=z.beta;
 }
 return {dig,max,coords,zero};
}
let uniformDigits=0;
execute(least,256,goal,(_,y)=>{uniformDigits+=6*y.n;});
const plannedRes=resolvePlans(planned(goal));
console.log("guarded per-coordinate pass:",JSON.stringify(plannedRes),"uniform state-digit volume:",uniformDigits);
