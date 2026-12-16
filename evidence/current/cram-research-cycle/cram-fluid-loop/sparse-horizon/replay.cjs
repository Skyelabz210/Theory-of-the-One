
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

const K=230, A=p0**BigInt(K);
const vec4=x=>as4(x);
const change=Array.from({length:4},(_,i)=>Array.from({length:4},(_,j)=>i===j?1n:0n));
let col=change, L=0,maxCone=0;const summary={};
function valuation(x,cap){
 if(x===0n)return cap;
 let k=0;while(x%p0===0n){x/=p0;k++;}return k;
}
function local(t,st,y,X){
 const ell=st.w-y.w, beta=y.beta, [d,J]=[as3(X).map(c=>c[0]),as3(X).map(c=>c[1])];
 const rho=st.x.map(c=>m(b*st.F+c[0],p0**BigInt(st.w)));
 const linear=p0**BigInt(ell+beta);
 const q=d.map((d,i)=>{
  const r=y.r[i],s=y.s[i],N=st.x[i][1];
  const ratio=m((N/p0**BigInt(s))*inv(rho[i]/p0**BigInt(r),A),A);
  const ed=ell+beta+2*s-2*r, ej=ell+beta+s-r;
  assert(ed>=0&&ej>=0);
  return m(linear*(d-3n*J[i])*inv(6n,A)-d*(p0**BigInt(ed))*ratio*ratio*inv(2n,A)
    +J[i]*(p0**BigInt(ej))*ratio,A);
 });
 return as4(d.map((v,i)=>[m(linear*(v+S(J,i-1)-J[i])+S(q,i-1)+S(q,i+1)-2n*q[i],A),
              m(linear*S(J,i-1)+S(q,i-1)-S(q,i+1),A)]));
}
const back=walk(320).states[2], broad=run(as4(back.x),320);
for(let t=6;t<HORIZON;t++){
 const st=broad.states.get(t),y=evalStep(st.x,st.F,st.w),ell=y.loss;
 assert(st.w-Math.max(...y.r,...y.s)>=K);
 const C=Math.max(0,...y.r.map((r,i)=>r-y.beta+2*Math.max(0,r-y.s[i])));
 maxCone=Math.max(maxCone,L+C-ell,L+1+Math.max(...y.r,...y.s));
 L+=ell;
 col=col.map(x=>local(t,st,y,x));
 const lo=Math.min(...col.flat().map(x=>valuation(x,K)));
 assert(lo<K);
 summary[t+1]={L,h:L-lo,cone:L+maxCone,col};
}
for(const t of [8,18,21,40,70,90,128,192,256]){
 const s=summary[t];console.log("tangent step",t,"safe locals",s.L,"sharp high-depth loss",s.h,"sufficient base width",s.cone);
}

const Fexp=summary[256].L, pp=p**BigInt(Fexp);
function rowsAt(t){
 const {L,col}=summary[t];const x=p**BigInt(Fexp-L);
 return [0,1,2,3].map(i=>col.map(c=>m(c[i]*x,A)));
}
// Work modulo 11^K. Row/column operations are unimodular;
// divide only compatible multiples of the current pivot power.
function smith(rows){
 const z=rows.map(r=>r.slice()), result=[];
 for(let k=0;k<4;k++){
  let ri=-1,cj=-1, small=K;
  for(let i=k;i<z.length;i++)for(let j=k;j<4;j++){
   const w=valuation(z[i][j],K);if(w<small){small=w;ri=i;cj=j;}
  }
  if(ri<0){result.push(K);continue;}
  [z[k],z[ri]]=[z[ri],z[k]];
  if(cj!==k)for(const r of z)[r[k],r[cj]]=[r[cj],r[k]];
  const h=p**BigInt(small),u=inv(z[k][k]/h,A);
  z[k]=z[k].map(x=>m(x*u,A));assert.equal(z[k][k],h);
  for(let i=k+1;i<z.length;i++){
   const d=z[i][k];assert.equal(d%h,0n);
   if(d!==0n){const v=d/h;for(let j=k;j<4;j++)z[i][j]=m(z[i][j]-v*z[k][j],A);}
  }
  for(let j=k+1;j<4;j++){
   assert.equal(z[k][j]%h,0n);
   // All rows below k already have column k equal to zero.
   z[k][j]=0n;
  }
  result.push(small);
 }
 return result;
}
const terminal=rowsAt(256),stack=[];
for(let t=7;t<=256;t++)stack.push(...rowsAt(t));
const a=smith(terminal),b1=smith(stack);
assert.deepEqual(a,[33,64,98,181]);assert.deepEqual(b1,[33,64,65,66]);
console.log("Smith valuations terminal and stack:",a.join(","),b1.join(","));
const g=[670166642972700241947548410522682n,1470177987202574982309434663931414n,985094022608473299592479477960207n];
const form=[ [1n,...g], [0n,1n,8n,4n] ];
const top=(r,x)=>r.reduce((s,v,i)=>s+v*x[i],0n);
const coords=([a,b,c,d])=>[a-g[0]*(b-8n*c-4n*d)-g[1]*c-g[2]*d,b-8n*c-4n*d,c,d];
for(const r of stack)for(let j=0;j<4;j++){
 const y=coords(Array.from({length:4},(_,i)=>i===j?1n:0n));
 const e=[33,64,65,65][j];
 assert.equal(m(top(r,y),p**BigInt(e)),0n);
}
// The verified inclusion plus equal finite index proves equality; no need
// to choose a particular Smith column change returned by the algorithm.

// Authentic modular acquisition from the simple integer seed at t0.
// The unique nonunit at initialization is not divided: J is exactly zero.
function sourceAt6(w) {
 let P=p**BigInt(w), F=1n;
 const d=[1n,-1n,0n], q=d.map(x=>m(x*inv(6n,P),P));
 let x=d.map((x,i)=>[m(x+S(q,i-1)+S(q,i+1)-2n*q[i],P),m(S(q,i-1)-S(q,i+1),P)]);
 for(let t=1;t<6;t++){
  const y=evalStep(x,F,w);assert(!y.stop);
  ({F,w}=y);x=y.next;
 }
 return {x,F,w};
}
const adequate=sourceAt6(215);
assert.equal(adequate.F,11n);assert(adequate.w>=210);
const independent=walk(215).states[2];
const P6=p**BigInt(Math.min(adequate.w,independent.w));
assert.deepEqual(read(adequate.x,P6),read(independent.x,P6));
console.log("source at step 6 acquired directly from integer seed; verified width",Math.min(adequate.w,independent.w));
const direct=as4(adequate.x);
function deepRun(x,w){
 let F=11n,W=w, s=read(as3(x),p**BigInt(W)), states=[s];
 for(let t=6;t<256;t++){
  const y=evalStep(s,F,W);assert(!y.stop);
  s=y.next;F=y.F;W=y.w;states.push(s);
 }
 return {states,width:W};
}
let comparisons=0;
for(const w of [132,134,144]){
 const P=p**BigInt(w), goal=w+Fexp+1, meas=p**BigInt(goal);
 assert(adequate.w>=goal);
 const source=direct.map(x=>m(x,meas)), canon=source.map(x=>m(x,P));
 // Same two authentic reads, with exact gap division.
 const sizes=[p**32n,p];
 const raw=form.map((r,i)=>m(top(r,source),P*sizes[i]));
 const gaps=raw.map((x,i)=>{const z=m(x-top(form[i],canon),P*sizes[i]);assert.equal(z%P,0n);return z/P;});
 const reconstructed=canon.map((x,i)=>m(x+P*coords([gaps[0],gaps[1],0n,0n])[i],meas));
 const rep=deepRun(reconstructed,goal), ref=deepRun(source,goal);
 assert(rep.width>=w&&ref.width>=w);
 for(let i=0;i<rep.states.length;i++){
  assert.deepEqual(read(rep.states[i],P),read(ref.states[i],P));comparisons+=4;
 }
 let misses=[];
 for(const shift of [[p**31n,0n,0n,0n],[0n,1n,0n,0n]]){
  const changed=source.map((x,i)=>m(x+P*coords(shift)[i],meas));
  const other=deepRun(changed,goal);
  const first=other.states.findIndex((u,i)=>u.some((c,j)=>c.some((x,k)=>m(x-ref.states[i][j][k],P)!==0n)));
  assert(first>=0);
  assert(other.states.at(-1).some((c,j)=>c.some((x,k)=>m(x-ref.states.at(-1)[j][k],P)!==0n)));
  misses.push(first+6);
 }
 assert.deepEqual(misses,[247,8]);console.log("target",w,"first difference when one deep or shallow digit is omitted",misses.join(","));
}
console.log("independent output coordinates matched by sparse acquisition:",comparisons);
