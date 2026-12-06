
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
const a=walk(16),b0=walk(22),deep=walk(60),large=walk(80);
assert.deepEqual(a.events,b0.events.slice(0,a.events.length));
function checkNest(lo,hi){
 for(let t=0;t<lo.states.length;t++){
  const {x,F,w}=lo.states[t],other=hi.states[t];
  assert.equal(F,other.F);assert.deepEqual(x,other.x.map(c=>v(c,p**BigInt(w))));
 }
}
checkNest(a,b0);checkNest(b0,deep);checkNest(deep,large);
assert.deepEqual(a.events.find(x=>x[0]===7),[7,[1,2,1],[0,1,0],1,1]);
console.log("guarded final states for widths 16,22,60,80:",a.t,b0.t,deep.t,large.t);
console.log("scale and digit costs at first two poles:",JSON.stringify(a.events.slice(0,2)));
console.log("deep lane pole count:",deep.events.length,"digits retained on last checked step",deep.states.at(-1).w);

// Construct two positive exact physical states with equal direct readings,
// equal total mass and equal momentum, and different next pressure readings.
// Use high signed residue representatives divided by an odd coprime reference,
// rather than reconstructing the huge prefix rational.
const reduced=(u,a)=>u.map(c=>c.map(y=>decodedR(y,a)));
for(const t of [4,7])for(let w=3;w<=12;w++){
 const st=large.states[t-4], P=p**BigInt(w),U=P*p**2n;
 assert(st.w>=w+2);
 const x=st.x.map(c=>v(c,U)),den=U+1n;
 const ds=[x[0][0],x[1][0],-x[0][0]-x[1][0]],
       js=[x[0][1],x[1][1],-x[0][1]-x[1][1]];
 const z=ds.map((d,i)=>[R(d,den*st.F),R(js[i],den*st.F)]);
 const pole=t===4?1:1;
 const other=ds.map((d,i)=>d+(i===pole?P:i===0?-P:0n));
 const zz=other.map((d,i)=>[R(d,den*st.F),R(js[i],den*st.F)]);
 assert(z.every(([d])=>plus(d,R(10000n))[0]>0n));assert(zz.every(([d])=>plus(d,R(10000n))[0]>0n));
 assert.equal(ds.reduce((a,b)=>a+b,0n),other.reduce((a,b)=>a+b,0n));
 const scale=(u,F)=>u.map(c=>c.map(y=>times(y,R(F))));
 assert.deepEqual(reduced(scale(z,st.F),P),reduced(scale(zz,st.F),P));
 const y=ref(z),y2=ref(zz), scale1=st.F*p;
 const first=reduced(scale(y,scale1),P),second=reduced(scale(y2,scale1),P);
 assert(first.some((c,i)=>c.some((x,j)=>x!==second[i][j])));
 assert.deepEqual(first.map(c=>v(c,P/p)),second.map(c=>v(c,P/p)));
 const evalX=evalStep(reduced(scale(z,st.F),U),st.F,w+2);
 const evalY=evalStep(reduced(scale(zz,st.F),U),st.F,w+2);
 assert.deepEqual(evalX.next.map(c=>v(c,P)),first);assert.deepEqual(evalY.next.map(c=>v(c,P)),second);
}
console.log("physical conserved aliases, sharp missing-one-digit checks:",20);

for(const t of [4,7]){
 const st=large.states[t-4],w=5,U=p**BigInt(w+1),P=U/p;
 const x=st.x.map(c=>v(c,U)), rho=x.map(z=>m(b*st.F+z[0],U));
 const y=evalStep(x,st.F,w+1), z=new Set();
 const r=y.r,s=y.s;
 const active=r.map((v,i)=>{
  if(y.beta+2*s[i]-2*v!==-1)return 0n;
  const ratio=m((x[i][1]/p**BigInt(s[i]))*inv(rho[i]/p**BigInt(v),p),p);
  return m(-ratio*ratio*inv(2n,p),p);
 });
 for(let a=0n;a<p;a++)for(let b=0n;b<p;b++){
  const dd=[a,b,-a-b],xx=x.map((c,i)=>[m(c[0]+P*dd[i],U),c[1]]);
  const o=evalStep(xx,st.F,w+1).next;
  const top=o.map((field,i)=>{
   const diff=m(field[0]-y.next[i][0],P);
   assert.equal(diff%(P/p),0n);return diff/(P/p);
  });
  const flux=dd.map((d,i)=>m(d*active[i],p));
  assert.deepEqual(top,flux.map((d,i)=>m(S(flux,i-1)+S(flux,i+1)-2n*d,p)));
  z.add(top.join(","));
  const PP=U*p,xxx=x.map((c,i)=>[m(c[0]+U*dd[i],PP),c[1]]);
  const high=evalStep(xxx,st.F,w+2).next;
  assert.deepEqual(high.map(c=>v(c,P)),y.next);
 }
 assert.equal(z.size,t===4?11:121);
 console.log("top-density-digit weights and image count",t,active.map(String).join(","),z.size);
}
// Distinct positive initial observations with equal mass and momentum, but
// only the second output has denominator prime 5 (ordinary exact dynamics).
const mk=a=>a.map((r,i)=>[R(r-10000n),R([1n,-1n,0n][i])]);
const one=mk([4n,9n,1n]),two=mk([10n,3n,1n]);
assert.deepEqual(reduced(one,6n),reduced(two,6n));
const yes=ref(two),no=ref(one);
assert(yes.flat().some(([,d])=>d%5n===0n));assert(no.flat().every(([,d])=>d%5n!==0n));
assert.deepEqual(yes.reduce((s,c)=>plus(s,c[0]),R(0n)),no.reduce((s,c)=>plus(s,c[0]),R(0n)));
console.log("same-frame denominator-discovery alias: new prime 5 only in second output");

const grid=oracle.slice();while(grid.length<7)grid.push(ref(grid.at(-1)));
let gg=0;
for(const u of grid){
 const a=u.map(([d])=>plus(R(10000n),d)[0]);
 for(let i=0;i<3;i++)for(let j=i+1;j<3;j++){
  const delta=abs(a[i]-a[j]);assert(delta>0n);
  // Oracle control for any independently authenticated projection at |delta|.
  assert.equal(gcd(m(a[i],delta),delta),1n);gg++;
 }
}
console.log("pairwise reduced-density-numerator difference gcd controls through step six:",gg);
