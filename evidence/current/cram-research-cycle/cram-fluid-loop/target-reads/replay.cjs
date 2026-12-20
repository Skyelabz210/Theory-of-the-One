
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


const P0=11n,precision=6;
function dag(n,seed,H,mode){
 const M=w=>P0**BigInt(w),at=i=>(i+n)%n;
 const states=[],pressure=[],valuation=[],tag=[],scale=[0];
 let sOps=0,gOps=0,sDigits=0,gDigits=0,peak=0,guards=0,skip=0, hits=0;
 function pull(t,i,j,w){
  if(w<=0)return 0n;if(w>110)throw Error("query exceeds ceiling");
  const memo=states[t]??=new Map(),id=2*i+j,old=memo.get(id);
  if(old?.w>=w){hits++;return m(old.x,M(w));}
  let x;
  if(!t)x=decodedR(seed[i][j],M(w));
  else{
   const s=t-1,B=M(tag[s].beta),v=(i,j)=>pull(s,at(i),j,w-tag[s].beta),g=i=>flux(s,at(i),w);
   // Reduced balanced linear update and nonlinear pressure-only dependency.
   x=j===0? B*(v(i,0)+(v(i-1,0)+v(i+1,0)-2n*v(i,0))*inv(6n,M(w))+(v(i-1,1)-v(i+1,1))*inv(2n,M(w)))
       +g(i-1)+g(i+1)-2n*g(i):
       B*((v(i-1,1)+v(i+1,1))*inv(2n,M(w))+(v(i-1,0)-v(i+1,0))*inv(6n,M(w)))
       +g(i-1)-g(i+1);
  }
  x=m(x,M(w));memo.set(id,{w,x});sOps++;sDigits+=w;peak=Math.max(peak,w);return x;
 }
 const rho=(t,i,w)=>m(pull(t,i,0,w)+(scale[t]>=w?0n:b*M(scale[t])),M(w));
 function Val(t,i,j,h){
  const memo=valuation[t]??=new Map(),id=2*i+j,old=memo.get(id);
  if(old&&(old.found||old.h>=h))return Math.min(old.h,h);
  // A lower bound is enough to certify pressure zero at a requested width.
  for(let k=(old?.h??0)+1;k<=h;k++){
   guards++;
   const z=j===0?rho(t,i,k):pull(t,i,1,k);
   if(z!==0n){memo.set(id,{found:true,h:k-1});return k-1;}
  }
  memo.set(id,{found:false,h});return h;
 }
 function flux(t,i,K){
  if(K<=0) return 0n;
  const item=pressure[t]??=new Map(),previous=item.get(i);
  if(previous?.w>=K){hits++;return m(previous.x,M(K));}
  const {r,beta}=tag[t], a=r[i], lim=Math.max(0,Math.ceil((K+a-beta)/2));
  const s=t===0&&seed[i][1][0]===0n?lim:Val(t,i,1,lim);
  const shift=beta+2*s-a;
  let x=0n;
  if(shift<K){
   assert(shift>=0);const w=K-shift, J=pull(t,i,1,s+w),A=rho(t,i,a+w);
   assert.equal(J%M(s),0n);assert.equal(A%M(a),0n);
   x=m(M(shift)*(J/M(s))**2n*inv(2n*(A/M(a)),M(w)),M(K));
  }else skip++;
  item.set(i,{w:K,x});gOps++;gDigits+=K;return x;
 }
 const exports=[];
 for(let t=0;t<=H;t++){
  if(mode==="warm")exports.push(Array.from({length:n},(_,i)=>[pull(t,i,0,precision),pull(t,i,1,precision)]));
  const r=Array.from({length:n},(_,i)=>Val(t,i,0,110));assert(!r.includes(110));
  const s=r.map((z,i)=>{const lim=Math.ceil(z/2);return t===0&&seed[i][1][0]===0n?lim:Val(t,i,1,lim);});
  const beta=Math.max(0,...r.map((x,i)=>x-2*s[i]));
  tag[t]={r,beta};scale.push(scale.at(-1)+beta);
 }
 const stats0={sOps,gOps,sDigits,gDigits,peak,guards,skip,hits};
 const target=m(flux(H,0,precision)-flux(H,n-1,precision),M(precision));
 return {target,stats0,stats:{sOps,gOps,sDigits,gDigits,peak,guards,skip,hits},exports,tag,scale};
}
function wideOracle(n,seed,H){
 let w=120,F=1n,x=seed.map(c=>rr(c,F,P0**BigInt(w))), seen=[], totals=0, widths=0;
 const V=P0**BigInt(precision);
 for(let t=0;t<=H;t++){
  const z=evalStep(x,F,w);
  assert(!z.stop&&z.w>=precision);
  seen.push({x:x.map(c=>c.map(z=>m(z,V))),raw:x,w,r:z.r,beta:z.beta,F});
  totals+=n*2;widths+=n*2*w;
  if(t===H){
   const P=P0**BigInt(w);
   const g=x.map(([d,j],i)=>{
    if(j===0n)return 0n;const r=z.r[i],s=z.s[i],h=z.beta+2*s-r;
    return m(P0**BigInt(h)*(j/P0**BigInt(s))**2n*inv(2n*(m(b*F+d,P)/P0**BigInt(r)),V),V);
   });
   return {target:m(g[0]-g.at(-1),V),seen,totals,widths,required:120-z.w+precision};
  }
  x=z.next;F=z.F;w=z.w;
 }
}
const pulses=[
 ["triad",3,256,fixture(3)],
 ["eight-cold",8,64,[0n,1n,2n,1n,0n,-1n,-2n,-1n].map(x=>[R(x,2n),R(0n)])],
 ["eight-warm",8,64,[0n,1n,2n,1n,0n,-1n,-2n,-1n].map((x,i)=>[R(x,2n),R(i%2===0?1n:-1n)])],
];
for(const [id,n,H,seed] of pulses){
 const only=dag(n,seed,H,"only"),all=dag(n,seed,H,"warm"),ref=wideOracle(n,seed,H);
 const V=P0**BigInt(precision);
 assert.equal(only.target,ref.target);assert.equal(all.target,ref.target);
 for(let t=0;t<=H;t++){
  const step=ref.seen[t];assert.deepEqual(all.exports[t],step.x);
  for(const z of [only,all]){assert.deepEqual(z.tag[t].r,step.r);assert.equal(z.tag[t].beta,step.beta);assert.equal(P0**BigInt(z.scale[t]),step.F);}
 }
 console.log(id,"contrast",String(only.target),"scale exponent output",only.scale.at(-1));
 console.log(id,"only guards",JSON.stringify(only.stats0),"only finished",JSON.stringify(only.stats));
 console.log(id,"warm finished",JSON.stringify(all.stats),"uniform compiler width requirement",ref.required,"uniform output coordinates",ref.totals);
 if(n===8){
  const alt=seed.reduce((a,j,i)=>plus(a,times(j[1],R(i%2===0?1n:-1n))),R(0n));
  const direct=decodedR(times(alt,R((H%2===0?1n:-1n)*P0**BigInt(only.scale[H]))),V);
  const target=ref.seen.at(-1).x.reduce((a,c,i)=>m(a+(i%2===0?c[1]:-c[1]),V),0n);
  assert.equal(direct,target);
  console.log(id,"alternating target computed directly from exact initial invariant; pressure reads needed after seed",0);
 }
}

// Pole-free local output: use source stencil views, not a whole collision.
let blind=0;
for(const n of [3,8,16,32])for(let ordinal=0;ordinal<128;ordinal++){
 const modulus=P0**6n,x=Array.from({length:n},(_,i)=>[BigInt(17*i-ordinal),BigInt(2*i*i+ordinal-10)]);
 const q=x.map((_,i)=>BigInt(ordinal*i*i-31*i+ordinal)),B=P0**BigInt(ordinal%3);
 const next=x.map(([d,j],i)=>[B*(d+S(x,i-1)[1]-j)+S(q,i-1)+S(q,i+1)-2n*q[i],
                      B*S(x,i-1)[1]+S(q,i-1)-S(q,i+1)]);
 const observe=(x,i,sgn)=>m(S(x,i-1)[0]-S(x,i+1)[0]+sgn*(S(x,i-1)[1]+S(x,i+1)[1]-2n*x[i][1]),modulus);
 x.forEach((_,i)=>{assert.equal(observe(next,i,-1n),m(B*observe(x,i,1n),modulus));blind++;});
}
console.log("direct local pressure-blind state projections checked (arbitrary nonlinear flux)",blind);

const fixtureOracle=wideOracle(3,fixture(3),8);
{
 const t=fixtureOracle.seen[4], V=P0**6n;
 assert.deepEqual(t.r,[0,1,0]);assert.equal(t.beta,1);
 const q=i=>{
  const [d,j]=t.x[i],rho=m(10000n*t.F+d,V);
  return m((d-3n*j)*inv(6n,V)+j*j*inv(2n*rho,V),V);
 };
 const ownPlaneJ=m(t.x[0][1]+q(0)-q(2),V);
 const fromOracle=fixtureOracle.seen[5].raw[1][1];
 assert.equal(fromOracle%P0,0n);
 assert.equal(m(fromOracle/P0,V),ownPlaneJ);
 console.log("step-4 pole plane own next momentum (old scale), mod 11^6:",String(ownPlaneJ));
}
{
 const t=fixtureOracle.seen[7], depth=5,V=P0**BigInt(depth),U=V*P0,P=U*P0;
 const u=t.raw.map(c=>c.map(v=>m(v,P))),old=evalStep(u,t.F,depth+2);
 const obs=(x,i)=>m(S(x,i-1)[0]-S(x,i+1)[0]-(S(x,i-1)[1]+S(x,i+1)[1]-2n*x[i][1]),V);
 const wanted=u.map((_,i)=>obs(old.next,i)), changes=[new Set(),new Set(),new Set()];
 for(let i=0n;i<P0;i++)for(let j=0n;j<P0;j++){
  const d=[i,j,-i-j],next=evalStep(u.map(([x,y],i)=>[m(x+V*d[i],P),y]),t.F,depth+2).next;
  assert.deepEqual(next.map((_,i)=>obs(next,i)),wanted);
  next.forEach((c,i)=>changes[i].add(String(m(c[1],V))));
 }
 assert.deepEqual(changes.map(a=>a.size),[11,11,11]);
 console.log("step-7 same-source reading fiber: blind coordinate variation count 1, individual momenta image counts",changes.map(x=>x.size).join(","));
}
