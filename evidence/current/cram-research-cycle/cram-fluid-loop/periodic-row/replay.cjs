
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

const field=97n,mm=x=>m(x,field);
const root=(n)=>{for(let x=0n;x<field;x++)if(mm(x*x)===n)return x;throw Error("missing root");};
const i=root(96n),s2=root(2n),s3=root(3n),half=inv(2n,field),third=inv(3n,field);
const mat=(a,b)=>a.map(r=>b[0].map((_,j)=>mm(r.reduce((s,x,k)=>s+x*b[k][j],0n))));
const det=a=>mm(a[0][0]*a[1][1]-a[0][1]*a[1][0]);
const trans=a=>a[0].map((_,j)=>a.map(r=>r[j]));
const ms=(a,b)=>a.map((r,j)=>r.map((x,k)=>mm(x-b[j][k])));
const ma=(a,b)=>a.map((r,j)=>r.map((x,k)=>mm(x+b[j][k])));
const I=[[1n,0n],[0n,1n]];
let checkF=0;
for(let z=1n;z<field;z++)if(mm(z**32n)===1n){
 const zz=inv(z,field);
 const mk=(a,b)=>{
  const c=mm((a+b)*half),s=mm((b-a)*half*inv(i,field));
  const v=mm(-i*s*inv(s3,field));
  return {A:[[mm((2n+c)*third),v],[v,c]],B:[[mm(s2*(1n-c)*third),mm(i*s2*inv(s3,field)*s)]],c,s};
 };
 const f=mk(z,zz),g=mk(zz,z);
 const A=f.A,B=f.B,a=trans(g.A),b=trans(g.B);
 assert.deepEqual(ms(I,mat(a,A)),mat(b,B));
 const stack=[B[0],mat(B,A)[0]], dual=[g.B[0],mat(g.B,g.A)[0]];
 assert.deepEqual(ms(I,mat(mat(a,a),mat(A,A))),mat(trans(dual),stack));
 assert.equal(det(stack),mm(-4n*i*f.s*(1n-f.c)*inv(3n*s3,field)));
 checkF++;
}
assert.equal(checkF,32);
assert(2n*26n**2n>35n**2n); // proves gamma_8 > 1/32 at pi/4
assert(10000n*10000n>3n*(32n*40n)**2n);
assert((10000n-32n*80n)**2n>3n*(32n*80n)**2n);
console.log("spectral algebra roots, certified test radii:",checkF,"b/1280 and b/2560");
function initial(a){
 return [0n,1n,2n,1n,0n,-1n,-2n,-1n].map((r,i)=>[R(r,2n), R(i%2===0?a:-a)]);
}
function coldWarm(a){
 const H=64, goal=5;
 const ini=initial(a), w0=100, P=p0**BigInt(w0);
 let u=ini.map(c=>rr(c,1n,P)),w=w0,F=1n,ref0=[{x:u,w,F}],e=0;
 let rational=ini;
 for(let t=0;t<=H;t++){
  if(t<=2){
   assert.deepEqual(u,rational.map(c=>rr(c,F,p0**BigInt(w))));
   if(t<2)rational=ref(rational);
  }
  if(t===H)break;
  const z=evalStep(u,F,w);
  assert(!z.stop);
  u=z.next;w=z.w;F=z.F;ref0.push({x:u,w,F});
 }
 const loss=w0-w, start=goal+loss;
 const two=invD(constDigits(2n,start));
 let state=ini.map(([[d,k],[J]])=>[k===2n?small(two,d):constDigits(d,start),constDigits(J,start)]),n=start;
 let count=0;
 for(let t=0;t<=H;t++){
  const v=ref0[t], mod=p0**BigInt(n);
  assert.equal(v.F,p0**BigInt(e));assert(v.w>=n);
  assert.deepEqual(state.map(c=>c.map(x=>observe(x,n))),v.x.map(c=>c.map(x=>m(x,mod))));
  let alt=zer(n);
  for(let i=0;i<8;i++)alt=add(alt,small(state[i][1],i%2===0?1n:-1n));
  const wanted=lift(constDigits(8n*a*(t%2===0?1n:-1n),n),e,n);
  assert.deepEqual(alt,wanted);count+=16;
  if(t===H)break;
  const out=output(state,n,e);assert(!out.stop&&out.n>=goal);
  state=out.x;n=out.n;e=out.e;
 }
 assert.equal(n,goal);
 console.log("8-plane alternating seed",String(a),"steps",H,"initial/last digits",start,n,
  "verified field readings",count,"last scale exponent",e);
}
coldWarm(0n);coldWarm(1n);
