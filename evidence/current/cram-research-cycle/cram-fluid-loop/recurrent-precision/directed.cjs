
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


const HORIZON=256, WIDTH=116, p0=11n;
const seedWalk=walk(WIDTH), st=seedWalk.states[2];
assert.equal(st.F,11n);
const as4=x=>[x[0][0],x[1][0],x[0][1],x[1][1]];
const as3=([d0,d1,j0,j1])=>[[d0,j0],[d1,j1],[-d0-d1,-j0-j1]];
const read=(x,P)=>x.map(c=>c.map(v=>m(v,P)));
function run(start,width,last=HORIZON){
 let x=read(as3(start),p0**BigInt(width)),F=11n,w=width;
 const states=new Map([[6,{x,F,w}]]),events=new Map();
 for(let t=6;t<last;t++){
  const y=evalStep(x,F,w);assert(!y.stop);
  if(y.loss||y.beta)events.set(t,y);
  x=y.next;F=y.F;w=y.w;states.set(t+1,{x,F,w});
 }
 return {states,events};
}
const raw=as4(st.x), ref0=run(raw,WIDTH), ref1=run(raw,WIDTH-12);
for(const [t,a] of ref1.states){
 const b=ref0.states.get(t);
 assert.equal(a.F,b.F);assert.deepEqual(a.x,read(b.x,p0**BigInt(a.w)));
}
const eq=(a,b)=>a.every((c,i)=>c.every((x,j)=>x===b[i][j]));
const target=5,P=p0**BigInt(target), maxLoss=WIDTH-ref0.states.get(HORIZON).w;
const depths=new Map(),witnesses=new Map();
for(let extra=0;extra<=maxLoss;extra++){
 let first=Infinity, firstAxis=-1;
 for(let i=0;i<4;i++){
  const x=raw.slice();x[i]+=p0**BigInt(target+extra);
  const y=run(x,WIDTH);
  for(const [t,a] of y.states){
   const b=ref0.states.get(t);
   assert(a.w>=target);
   if(a.F!==b.F||!eq(read(a.x,P),read(b.x,P))){
    if(!depths.has(t)||depths.get(t)<extra+1){depths.set(t,extra+1);witnesses.set(t,i);}
    if(t<first){first=t;firstAxis=i;}
   }
  }
 }
 if(first<Infinity)console.log("extra digits",extra,"first divergent target step",first,"axis",firstAxis);
}
console.log("total checked pressure events, safe source extra digits:",ref0.events.size,maxLoss);
for(const t of [8,18,21,40,70,90,128,192,256])console.log("step",t,"exhibited source extra digit lower bound",depths.get(t)??0,"conservative width loss",WIDTH-ref0.states.get(t).w);
