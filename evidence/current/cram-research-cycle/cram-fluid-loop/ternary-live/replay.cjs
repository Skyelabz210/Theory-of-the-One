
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
const tri=[
 [[1n,0n,2n],[0n,1n,2n]],
 [[2n,0n,1n],[0n,0n,0n]],
 [[1n,0n,2n],[0n,2n,1n]],
];
for(let i=0;i<3;i++) assert.deepEqual(chart(...tri[i],3n),tri[(i+1)%3]);
assert.deepEqual(tri.map(([h])=>gap(h,3n)),[[1n,1n,1n],[2n,2n,2n],[1n,1n,1n]]);
const [h0,j0]=tri[0],hOther=v(h0.map((x,i)=>x+[1n,1n,-2n][i]),3n);
assert.deepEqual(gap(h0,3n),gap(hOther,3n));
assert.deepEqual(chart(hOther,j0,3n)[1],[2n,2n,2n]);
// The seed receives exactly one extra authentic density digit. Neither the
// recurrent runtime nor its packet decoder receives the rational oracle.
function packet(xs,t,decoded,f,p,sgn){
 return xs.map((c,i)=>c.map((x,j)=>{
  for(let h=1;h<=t;h++)x+=sgn*f[h]*decoded[t-h][i][j];return m(x,p);
 }));
}
let stateChecks=0,coordinateChecks=0;
for(let k=1;k<=8;k++){
 const p=3n**BigInt(k),p1=p*3n;
 const d1=oracle[2].map(([d])=>decodedR(times(d,R(27n)),p1));
 const diff=m(d1[1]-d1[0],p1);
 assert.equal(diff%3n,0n);const a=diff/3n;
 let h=v([a,a-d1[1],a+d1[0]],p);
 let J=oracle[2].map(c=>rr(c,27n,p)[1]);
 const f=coeffs(p),decoded=[];
 for(let t=0;t<=H;t++){
  decoded[t]=packet(packet([h,J],t,decoded,f,p,1n),t,decoded,f,p,-1n);
  assert.deepEqual(decoded[t],[h,J]);[h,J]=decoded[t];
  assert.deepEqual([v(h,3n),v(J,3n)],tri[t%3]);stateChecks++;
  if(t<=2){
   const want=oracle[t+2].map(c=>rr(c,27n,p));
   assert.deepEqual(gap(h,p),want.map(x=>x[0]));assert.deepEqual(J,want.map(x=>x[1]));
   coordinateChecks+=6;
  }
  if(t<H)[h,J]=chart(h,J,p);
 }
}
console.log("ternary state checks, rational coordinate checks:",stateChecks,coordinateChecks);

function oddRun(prime,width,init,scale,offset=0){
 let w=width,F=scale, x=init.map(c=>rr(c,F,prime**BigInt(w)));
 const poles=[], losses=[], history=[];
 for(let t=0;t<=H;t++){
  const p=prime**BigInt(w), ds=x.map(z=>z[0]),js=x.map(z=>z[1]);
  history.push([w,F,x]);
  const rho=ds.map(d=>m(10000n*F+d,p));
  const bad=rho.map((x,i)=>x%prime===0n?i:-1).filter(i=>i>=0);
  if(t===H)break;
  let boost=1n;
  if(bad.length){
   for(const i of bad){
    if(rho[i]===0n)return {history,poles,losses,exhausted:t+offset};
    let s=prime;while(rho[i]%(s*prime)===0n)s*=prime;
    if(s>boost)boost=s;
   }
   poles.push([t+offset,...bad]);losses.push(String(boost));
  }
  const P=p/boost;
  const q=ds.map((d,i)=>{
   const l=boost*(d-3n*js[i])*inv(6n,P);
   const nonlinear=rho[i]%prime===0n?
     (()=>{let s=prime;while(rho[i]%(s*prime)===0n)s*=prime;return (boost/s)*js[i]**2n*inv(2n*(rho[i]/s),P);})():
     boost*js[i]**2n*inv(2n*rho[i],P);
   return m(l+nonlinear,P);
  });
  x=ds.map((d,i)=>[m(boost*(d+S(js,i-1)-js[i])+S(q,i-1)+S(q,i+1)-2n*q[i],P),
                  m(boost*S(js,i-1)+S(q,i-1)-S(q,i+1),P)]);
  if(boost!==1n){F*=boost;for(let s=boost;s>1n;s/=prime)w--;}
 }
 return {history,poles,losses};
}
for(const [p,start,F,pole,entry,period] of [
 [5n,2,5n**4n,[],1,4],[7n,2,7n,[],0,12],[13n,3,13n,[],0,60],
 [17n,0,1n,[[7,2]],10,80],[19n,0,1n,[[17,1]],18,90],
]){
 const a=oddRun(p,5,oracle[start],F),bb=oddRun(p,8,oracle[start],F);
 assert.deepEqual(a.poles,pole);assert.deepEqual(bb.poles,pole);
 for(let t=0;t<=H;t++){
  const [w,F,x]=a.history[t], P=p**BigInt(w);
  assert.equal(F,bb.history[t][1]);assert.deepEqual(x,bb.history[t][2].map(c=>v(c,P)));
  if(t+start<oracle.length)assert.deepEqual(x,oracle[t+start].map(c=>rr(c,F,P)));
 }
 const key=t=>a.history[t][2].map(c=>v(c,p)).flat().join(",");
 assert.equal(key(entry),key(entry+period));
 assert.equal(new Set(Array.from({length:period},(_,j)=>key(entry+j))).size,period);
 console.log("prime",String(p),"seed step",start,"poles",JSON.stringify(pole),"cycle after seed",entry,"length",period);
}

const ctl=oddRun(11n,16,oracle[4],1n,4);

console.log("mod11 control from physical step 4: poles",JSON.stringify(ctl.poles),"scale multipliers",ctl.losses.join(","),"last guarded state",ctl.exhausted??ctl.other??(ctl.history.length+3));

const [w11,F11,x11]=ctl.history.at(-1);
const p11=11n**BigInt(w11);
const val11=x=>{let t=0;if(x===0n)return ">="+w11;while(x%11n===0n){x/=11n;t++;}return t;};
const stop11=x11.map(([d,j])=>[val11(m(10000n*F11+d,p11)),val11(j)]);
console.log("mod11 stop state per-plane [v(rho), v(J)]:",JSON.stringify(stop11));

function optimized11(width){
 const p=11n;let F=1n,w=width;
 let x=oracle[4].map(c=>rr(c,F,p**BigInt(w))), events=[];
 function vp(y){let z=0;while(y!==0n&&y%p===0n){y/=p;z++;}return y===0n?w:z;}
 for(let t=4;t<=H;t++){
  const P=p**BigInt(w),ds=x.map(c=>c[0]),js=x.map(c=>c[1]),rho=ds.map(d=>m(b*F+d,P));
  const a=rho.map(vp),s=js.map(vp);
  if(a.includes(w))return {events,stop:t,why:"insufficient density digits"};
  const beta=Math.max(0,...a.map((z,i)=>z-2*s[i]));
  const loss=Math.max(0,...a,...a.map((z,i)=>2*(z-s[i])-beta));
  if(loss>=w)return {events,stop:t,why:"insufficient quotient precision"};
  const Q=P/p**BigInt(loss),B=p**BigInt(beta);
  if(loss)events.push([t,a,s,beta,loss]);
  const q=ds.map((d,i)=>{
   const lin=B*(d-3n*js[i])*inv(6n,Q);
   if(js[i]===0n)return m(lin,Q);
   const j0=js[i]/p**BigInt(s[i]),r0=rho[i]/p**BigInt(a[i]),e=beta+2*s[i]-a[i];
   return m(lin+p**BigInt(e)*j0*j0*inv(2n*r0,Q),Q);
  });
  x=ds.map((d,i)=>[m(B*(d+S(js,i-1)-js[i])+S(q,i-1)+S(q,i+1)-2n*q[i],Q),
                 m(B*S(js,i-1)+S(q,i-1)-S(q,i+1),Q)]);
  F*=B;w-=loss;
 }
 return {events,stop:H};
}
const a11=optimized11(16), b11=optimized11(22);
assert.deepEqual(a11.events,b11.events.slice(0,a11.events.length));
assert.deepEqual(a11.events.find(x=>x[0]===7),[7,[1,2,1],[0,1,0],1,2]);
console.log("mod11 cancellation-aware guarded widths 16 and 22:",JSON.stringify([a11,b11]));
