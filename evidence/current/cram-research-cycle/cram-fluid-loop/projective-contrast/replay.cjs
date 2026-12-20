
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



const P0=11n;
function val(x,cap){if(x===0n)return cap;let a=0;while(x%P0===0n){x/=P0;a++;}return a;}
function leading(x,F,w){
 const P=P0**BigInt(w), y=evalStep(x,F,w);assert(!y.stop&&y.beta>0);
 const z=x.map(([d,J],i)=>{
  const r=y.r[i],s=y.s[i],rho=m(b*F+d,P),power=y.beta+2*s-r;
  assert(power>=0);
  return power===0?m((J/P0**BigInt(s))**2n*inv(2n*(rho/P0**BigInt(r)),P0),P0):0n;
 });
 assert(z.some(x=>x!==0n));
 return {z,y};
}
function key(z){
 let q=z.map(x=>m(x-z[2],P0));
 if(q[0]!==0n)return "A"+String(m(q[1]*inv(q[0],P0),P0));
 if(q[1]!==0n)return "B";
 return "constant";
}
function unit([d,J]){
 const q=d.map((d,i)=>m((d-3n*J[i])*inv(6n,P0)+J[i]**2n*inv(2n*d,P0),P0));
 return [d.map((d,i)=>m(d+S(J,i-1)-J[i]+S(q,i-1)+S(q,i+1)-2n*q[i],P0)),
        J.map((_,i)=>m(S(J,i-1)+S(q,i-1)-S(q,i+1),P0))];
}
const table=new Map();
for(let k=0;k<12;k++){
 const q=k===11?[0n,1n,0n]:[1n,BigInt(k),0n];
 let y=[q.map((x,i)=>m(S(q,i-1)+S(q,i+1)-2n*x,P0)),q.map((_,i)=>m(S(q,i-1)-S(q,i+1),P0))];
 let run=0;
 while(!y[0].includes(0n)){assert(run<10);y=unit(y);run++;}
 assert(y[0].some((x,i)=>x===0n&&y[1][i]!==0n));
 table.set(key(q),run);
}
for(let a=0n;a<P0;a++)for(let b=0n;b<P0;b++)if(a||b)assert(m(a*a+b*b+(-a-b)**2n,P0)!==0n);
// Exact witnesses that the conditional exceptional exit is genuinely possible.
let exceptional=0;
for(let e=1;e<=16;e++)for(let S0=0;2*S0<e;S0++){
 const F=P0**BigInt(e),J=[1n,-12n,11n].map(z=>z*P0**BigInt(S0));
 const B=b*F,w=e+8,P=P0**BigInt(w);
 const a=[7n,30000n-7n-121n*7n,121n*7n],rho=a.map(z=>z*F);
 assert(rho.every(x=>x>0n));assert.equal(rho.reduce((a,b)=>a+b,0n),3n*B);assert.equal(J.reduce((a,b)=>a+b,0n),0n);
 const first=rho.map((x,i)=>[m(x-B,P),m(J[i],P)]);
 const second=rho.map((x,i)=>[m(x-B+F*[1n,-1n,0n][i],P),m(J[i],P)]);
 assert.deepEqual(first.map(v=>v.map(x=>m(x,F))),second.map(v=>v.map(x=>m(x,F))));
 const {z,y}=leading(first,F,w), n=leading(second,F,w);
 assert.equal(y.beta,e-2*S0);assert.equal(n.y.beta,e-2*S0);
 assert.equal(key(z),"constant");assert.notEqual(key(n.z),"constant");
 assert(y.next.flat().every(x=>x%P0===0n));
 assert(n.y.next.flat().some(x=>x%P0!==0n));exceptional++;
}
// On the named pulse: projective table forecasts the next pole time, using
// positive leading scale bumps only; no forecasting absolute state here.
const trajectory=walk(148);
const horizons=trajectory.events.map(x=>x[0]);
let predicted=0, exceptions=[], constant=0, seen=new Set();
for(let i=0;i<horizons.length;i++){
 const t=horizons[i], {x,F,w}=trajectory.states[t-4];
 const {z,y}=leading(x,F,w),e=val(F,w+20),smin=Math.min(...y.s);
 if(y.beta+2*smin===e)exceptions.push([t,e,y.beta,smin,key(z)]);
 if(key(z)==="constant"){constant++;continue;}
 if(i+1<horizons.length){assert.equal(t+1+table.get(key(z)),horizons[i+1]);predicted++;}
 seen.add(key(z));
}
assert.equal(constant,0);
console.log("positive matched-observation constant vs nonconstant exits:",exceptional);
console.log("named pulse return-time predictions, observed classes:",predicted,seen.size);
console.log("named pulse necessary constant-exit-condition candidates:",JSON.stringify(exceptions));

function qScaled(x,F,w){
 const P=P0**BigInt(w),y=evalStep(x,F,w);assert(!y.stop);
 const Q=P0**BigInt(y.w), B=P0**BigInt(y.beta);
 const fq=x.map(([d,j],i)=>{
  const r=y.r[i],s=y.s[i],rho=m(b*F+d,P);
  const lin=B*(d-3n*j)*inv(6n,Q);
  const g=j===0n?0n:P0**BigInt(y.beta+2*s-r)*(j/P0**BigInt(s))**2n*inv(2n*(rho/P0**BigInt(r)),Q);
  return m(lin+g,Q);
 });
 return {y,fq};
}
function minimalContrastStep(x,F,w) {
 const {y,fq}=qScaled(x,F,w), Q=P0**BigInt(y.w),generic=P0**BigInt(y.beta);
 // Remove the ordinary linear component before the scale decision.
 const g=fq.map((v,i)=>m(v-generic*(x[i][0]-3n*x[i][1])*inv(6n,Q),Q));
 const C=[m(g[0]-g[2],Q),m(g[1]-g[2],Q),0n];
 const k=Math.min(y.beta,val(C[0],y.w),val(C[1],y.w));
 assert(k<y.w);
 const div=P0**BigInt(k), M=Q/div, B=generic/div;
 const q=C.map((u,i)=>{
  assert.equal(u%div,0n);
  return m(u/div+B*(x[i][0]-3n*x[i][1])*inv(6n,M),M);
 });
 const next=x.map(([d,j],i)=>[m(B*(d+S(x,i-1)[1]-j)+S(q,i-1)+S(q,i+1)-2n*q[i],M),
                              m(B*S(x,i-1)[1]+S(q,i-1)-S(q,i+1),M)]);
 assert.deepEqual(next.map(c=>c.map(x=>m(x*div,Q))),y.next);
 return {beta:y.beta-k, gain:k,next, width:y.w-k};
}
let exactCases=0;
for(let e=1;e<=16;e++)for(let s=0;2*s<e;s++){
 const F=P0**BigInt(e), J=[1n,-12n,11n].map(x=>x*P0**BigInt(s)),w=48,P=P0**BigInt(w);
 const rho=[1n,144n,121n].map(a=>R(3n*b*F*a,266n));
 const x=rho.map((a,i)=>[decodedR(sub(a,R(b*F)),P),m(J[i],P)]);
 const result=minimalContrastStep(x,F,w);
 assert.equal(result.beta,0);assert.equal(result.gain,e-2*s);
 const Q=P0**BigInt(result.width);
 const ds=x.map(c=>c[0]),js=x.map(c=>c[1]),q=ds.map((x,i)=>m((x-3n*js[i])*inv(6n,Q),Q));
 const lin=ds.map((d,i)=>[m(d+S(js,i-1)-js[i]+S(q,i-1)+S(q,i+1)-2n*q[i],Q),
                          m(S(js,i-1)+S(q,i-1)-S(q,i+1),Q)]);
 assert.deepEqual(result.next,lin); exactCases++;
}
let improvements=0;
for(const t of horizons){
 const {x,F,w}=trajectory.states[t-4];
 if(minimalContrastStep(x,F,w).gain>0)improvements++;
}
assert.equal(improvements,0);
console.log("constant exact-pressure poles removed by contrast-before-scale; gains on named pulse:",exactCases,improvements);
const depth=16,w=50,U=P0**BigInt(w),V=P0**BigInt(depth);
const eps=R(V,1n+U),base=oracle[3];
const other=base.map(([d,j],i)=>[plus(d,times(eps,R([0n,1n,-1n][i]))),j]);
assert(other.every(([d])=>plus(d,R(b))[0]>0n));
const st=[base,other].map(c=>c.map(c=>rr(c,1n,U)));
const [g,h]=st.map(x=>qScaled(x,1n,w));
const reading=x=>x.map(c=>c.map(y=>m(y,V)));
assert.deepEqual(reading(st[0]),reading(st[1]));
assert.deepEqual(g.fq.map(x=>m(x,V)),h.fq.map(x=>m(x,V)));
assert.deepEqual([g.y.r,g.y.s],[h.y.r,h.y.s]);
assert.deepEqual(reading(g.y.next),reading(h.y.next));
const [at4,alt4]=[g.y,h.y].map(y=>qScaled(y.next,y.F,y.w));
assert.deepEqual([at4.y.r,at4.y.s],[alt4.y.r,alt4.y.s]);
const cq=m((alt4.fq[1]-alt4.fq[0])-(at4.fq[1]-at4.fq[0]),V);
assert.equal(val(cq,depth),15);
const diff=alt4.y.next.flat().map((y,i)=>val(m(y-at4.y.next.flat()[i],V),depth));
assert.equal(Math.min(...diff),15);
console.log("augmented direct+current-flux+valuation alias: same step-3 and step-4 direct digits, changed pressure contrast and step-5 direct output order:",15);
