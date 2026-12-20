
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

const st=walk(48).states[2];
assert.equal(st.F,11n);
const row=[[9n,0n,8n,7n],[4n,7n,7n,3n]];
const add=(a,b)=>a.map((x,i)=>x+b[i]);
const reduced=(a,P)=>a.map(x=>v(x,P));
const as4=x=>[x[0][0],x[1][0],x[0][1],x[1][1]];
const as3=([d0,d1,j0,j1])=>[[d0,j0],[d1,j1],[-d0-d1,-j0-j1]];
const project=x=>row.map(r=>r.reduce((s,z,i)=>s+z*x[i],0n));
const d0=st.x.map(c=>m(c[0],p)),j0=st.x.map(c=>m(c[1],p));
assert.deepEqual([d0,j0],[[8n,6n,8n],[2n,0n,9n]]);
// Independently derive the rows with derivative multiplication in F11.
const tryBasis=e=>{
 const [d,j]=[as3(e).map(c=>c[0]),as3(e).map(c=>c[1])];
 const q=d.map((x,i)=>{
  const rho=m(b*st.F+d0[i],p),jv=j0[i];
  return m((x-3n*j[i])*inv(6n,p)+jv*j[i]*inv(rho,p)
     -jv*jv*x*inv(2n*rho*rho,p),p);
 });
 const next=d.map((x,i)=>m(x+S(j,i-1)-j[i]+S(q,i-1)+S(q,i+1)-2n*q[i],p));
 const flux=next.map((x,i)=>m(x*[9n,4n,5n][i],p));
 return v([flux[0]-flux[2],flux[1]-flux[2]],p);
};
const columns=Array.from({length:4},(_,j)=>tryBasis(Array.from({length:4},(_,i)=>i===j?1n:0n)));
assert.deepEqual(row,row.map((_,i)=>columns.map(c=>c[i])));
function flux(x,F,w){
 const P=p**BigInt(w),Y=evalStep(x,F,w),Q=p**BigInt(Y.w),B=p**BigInt(Y.beta);
 const g=x.map(([d,j],i)=>{
  const a=m(b*F+d,P),r=Y.r[i],s=Y.s[i],lin=B*(d-3n*j)*inv(6n,Q);
  if(j===0n)return m(lin,Q);
  return m(lin+p**BigInt(Y.beta+2*s-r)*(j/p**BigInt(s))**2n*inv(2n*(a/p**BigInt(r)),Q),Q);
 });
 return [Y,[m(g[0]-g[2],Q),m(g[1]-g[2],Q)]];
}
function gate(w,deltas,exhaust){
 const P=p**BigInt(w),U=P*p,T=P/p;
 const representative=as4(st.x).map(x=>m(x,P));
 const cut=as3(representative), l=project(representative);
 const [base6,f6]=flux(reduced(cut,U),11n,w+1);
 const [base8,f8]=flux(base6.next,base6.F,base6.w);
 assert.equal(base8.beta,1);assert.equal(base8.loss,1);
 const fs=new Set();
 for(const delta of deltas){
  const x4=add(representative,delta.map(x=>P*x)),x=reduced(as3(x4),U);
  const [act6,g6]=flux(x,11n,w+1);
  assert.deepEqual(v(g6,P),v(f6,P));
  assert.deepEqual(reduced(act6.next,P),reduced(base6.next,P));
  const [act8,g8]=flux(act6.next,act6.F,act6.w);
  const actualRead=project(x4).map(x=>m(x,U));
  const [a,b]=actualRead.map((s,i)=>{const diff=m(s-l[i],U);assert.equal(diff%P,0n);return diff/P;});
  assert.deepEqual(v(g8.map((x,i)=>x-f8[i]),P),[T*a,T*b]);
  const dc=[b-2n*a,a-2n*b,a+b],jc=[-b,a,b-a];
  const out=base8.next.map(([d,j],i)=>v([d+T*dc[i],j+T*jc[i]],P));
  assert.deepEqual(out,act8.next);
  fs.add([a,b].join(","));
 }
 if(exhaust)assert.equal(fs.size,121);
 return deltas.length*6;
}
let all=[];
for(let i=0;i<14641;i++){
 const n=BigInt(i);all.push([n%p,n/p%p,n/(p*p)%p,n/(p*p*p)%p]);
}
gate(5,all,true);
let seed=991n, checks=0;
for(let w=3;w<=12;w++){
 const xs=Array.from({length:96},()=>Array.from({length:4},()=>{seed=m(48271n*seed,2147483647n);return m(seed,p);}));
 checks+=gate(w,xs,false);
}
console.log("exhaustive hidden perturbations, contrast image, sampled output coordinate controls:",all.length,121,checks);
function forward(x,w){
 let F=11n;const history={};
 for(let t=6;t<=17;t++){
  const y=evalStep(x,F,w);assert(y.next!==undefined);
  x=y.next;F=y.F;w=y.w;history[t+1]=y;
 }
 return history;
}
const width=5, P=p**BigInt(width),V=P*p,U=V*p,source=reduced(st.x,U), history=forward(source,width+2);
assert.equal(history[8].loss,1);assert.equal(history[18].loss,1);
assert.equal(history[18].w,width);
const before=as4(source);
let witness=null;
for(const d of all){
 const other=add(before,d.map(x=>V*x));
 assert.deepEqual(v(other,V),v(before,V));
 const after=forward(reduced(as3(other),U),width+2);
 assert.deepEqual(reduced(after[8].next,P),reduced(history[8].next,P));
 if(JSON.stringify(after[18].next,(_,x)=>typeof x==="bigint"?String(x):x)!==JSON.stringify(history[18].next,(_,x)=>typeof x==="bigint"?String(x):x)){
  witness=d;assert.deepEqual(reduced(after[18].next,P/p),reduced(history[18].next,P/p));break;
 }
}
assert(witness!==null);
console.log("second-pole alias, hidden source delta / 11^(w+1):",witness.map(String).join(","));

function nextDigit(delta){
 const after=forward(reduced(as3(add(before,delta.map(x=>V*x))),U),width+2);
 return after[18].next.flat().map((v,i)=>{
  const d=m(v-history[18].next.flat()[i],P);
  assert.equal(d%(P/p),0n);return d/(P/p);
 });
}
const mat=Array.from({length:4},(_,i)=>nextDigit(Array.from({length:4},(_,j)=>i===j?1n:0n)));
for(let i=0;i<121;i++){
 const u=all[(137*i)%all.length], target=nextDigit(u);
 assert.deepEqual(target,target.map((_,j)=>m(mat.reduce((s,x,k)=>s+x[j]*u[k],0n),p)));
}
console.log("second-pole missing top coordinate columns (d0,J0,d1,J1,d2,J2):",mat.map(c=>c.join(",")).join(";"));

let secondChecks=0;
const axis=[3n,0n,4n,4n,4n,7n],L=[1n,7n,8n,8n];
for(let w=3;w<=12;w++){
 const P=p**BigInt(w),W=P*p,U=W*p;
 const x0=as4(st.x).map(a=>m(a,W)), raw=forward(reduced(as3(x0),U),w+2)[18].next.flat();
 for(let i=0;i<96;i++){
  const d=all[(619*i+w)%all.length],y=add(x0,d.map(x=>W*x));
  const sourceGap=m(L.reduce((s,c,j)=>s+c*(y[j]-x0[j]),0n),U);
  assert.equal(sourceGap%W,0n);const digit=sourceGap/W;
  const want=raw.map((x,i)=>m(x+(P/p)*digit*axis[i],P));
  const got=forward(reduced(as3(y),U),w+2)[18].next.flat();
  assert.deepEqual(got,want);secondChecks+=6;
 }
}
console.log("second-pole deeper contrast coordinate controls:",secondChecks);
