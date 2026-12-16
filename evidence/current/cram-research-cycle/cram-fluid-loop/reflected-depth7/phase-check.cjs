'use strict';
const assert=require('node:assert/strict');
'use strict';


const mod=(x,m)=>(x%m+m)%m;
function inverse(x,m) {
  // All scored experiments are over a power of 11.
  x=mod(x,m);
  let u=1n;
  while(u<11n && x*u%11n!==1n)u++;
  assert.ok(u<11n);
  let q=11n;
  while(q<m){q=q*q; if(q>m)q=m; u=mod(u*(2n-x*u),q);}
  return u;
}
function val(x,p,w){
  if(x===0n)return w;
  let k=0;while(k<w&&x%p===0n){k++;x/=p}return k;
}
function full([d0,d1,j0,j1]){return [[d0,d1,-d0-d1],[j0,j1,-j0-j1]]}
function step(state,p){
  let {x,e,w}=state;
  const [d,j]=full(x);
  const rho=d.map(v=>v+10000n*p**BigInt(e));
  const r=rho.map(v=>val(v,p,w)),s=j.map(v=>val(v,p,w));
  assert.ok(r.every(v=>v<w));
  const beta=Math.max(0,...r.map((v,i)=>v-2*s[i]));
  // Conservative density/momentum error budget, deliberately not the shape chart.
  const loss=Math.max(0,...r.map(v=>2*v-beta));
  assert.ok(w>loss);
  w-=loss;
  const m=p**BigInt(w), B=p**BigInt(beta), h=inverse(2n,m), h6=inverse(6n,m);
  const g=rho.map((R,i)=>{
    const a=p**BigInt(r[i]), J=B*j[i]*j[i];
    assert.equal(J%a,0n);
    return mod(J/a*inverse(2n*(R/a),m),m);
  });
  x=[0,1,0,1].map((i,k)=>{
    const l=(i+2)%3,q=(i+1)%3;
    const z=k<2 ? B*h*(d[i]+j[l]-j[q])+g[l]+g[q]-2n*g[i]
                : B*(h6*(d[l]-d[q])-h*j[i])+g[l]-g[q];
    return mod(z,m);
  });
  return {x,e:e+beta,w,beta};
}



class Factored {
  constructor(p,cap,target){
    Object.assign(this,{p,cap,target,t:0,e:0,w:cap,k:cap,a:1n,X:1n,J:0n});
  }
  pow(k){return this.p**BigInt(k)}
  fields(m){
    const x=mod(this.a*this.X,m), j=mod(this.a*this.J,m);
    return [mod(2n*x,m),mod(-x,m),0n,j];
  }
  plan(){
    if(this.t===0)return {r:0,initial:true,w1:this.w,k1:this.k};
    const {p,k,w,X,J,e,a}=this, N=this.pow(k);
    assert.ok(e+w>=k);
    const L=this.pow(Math.max(0,k-e));
    const lambda=L===1n?0n:this.pow(e)*mod(10000n*inverse(a,L),L);
    const R=mod(lambda-X,N);
    const r=val(R,p,k);
    if(r===k)return {r,R,reason:'valuation unresolved'};
    if(r && J%p===0n)return {r,R,reason:'nonunit momentum at density pole'};
    const w1=r?Math.min(w,k-r):w;
    const k1=k;
    return {r,R,w1,k1,reason:w1<this.target?'target below capacity gate':null};
  }
  advance(){
    const q=this.plan();if(q.reason)return q;
    const {r,R,w1,k1}=q, {a,X,J}=this;
    if(q.initial){this.X=inverse(2n,this.pow(this.k));this.J=this.X;this.t++;return {...q,g:0n};}
    if(r===0){
      const N=this.pow(this.k), h=inverse(2n,N), F=mod(J*J*inverse(2n*R,N),N);
      const S=mod(h*(X-J),N);
      this.X=mod(S+F,N);this.J=mod(S-F,N);this.t++;
      return {...q,g:mod(a*F,this.pow(w1))};
    }
    const M=this.pow(w1), B=this.pow(r), N=this.pow(k1), L=this.pow(k1-r);
    const F=mod(inverse(2n,L)*B*(X-J)+J*J*inverse(2n*(R/B),L),L);
    const invF=inverse(F,L);
    const g=mod(a*J*J*inverse(2n*(R/B),M),M);
    this.a=mod(a*F,M);this.X=1n;this.J=mod(-1n+B*mod((X-J)*invF,L),N);
    const newE=this.e+r;
    this.e=newE;this.w=w1;this.k=k1;this.t++;
    return {...q,g};
  }
}
function refFlux(q,p,beta,m){
  const [d,j]=full(q.x), R=10000n*p**BigInt(q.e)+d[1];
  const r=val(R,p,q.w), factor=p**BigInt(r), num=p**BigInt(beta)*j[1]**2n;
  assert.equal(num%factor,0n);
  return mod(num/factor*inverse(2n*(R/factor),m),m);
}



const p=11n, pow=n=>p**BigInt(n);
function conv(a,b,L,m=0n) {
 const c=Array(L).fill(0n);
 for(let i=0;i<a.length&&i<L;i++) if(a[i]) for(let j=0;j<b.length&&i+j<L;j++) if(b[j]) c[i+j]+=a[i]*b[j];
 return m?c.map(z=>mod(z,m)):c;
}
function homPhi(a,b) {
 const L=2*Math.max(a.length,b.length)-1;
 const aa=conv(a,a,L),ab=conv(a,b,L),bb=conv(b,b,L);
 return [aa.map((z,i)=>z-ab[i]-bb[i]),aa.map((z,i)=>z-ab[i]+bb[i])];
}
const [A,B]=homPhi(...homPhi(...homPhi([0n,1n],[1n])));
function phaseMap(K) {
 const M=K-1, L=M+1, ring=pow(M);
 const a=Array.from({length:L},(_,i)=>mod(i===0?(A[0]/p):(A[i]??0n)*pow(i-1),ring));
 assert.equal(A[0]%p,0n);
 const b=Array.from({length:L},(_,i)=>mod((B[i]??0n)*pow(i),ring));
 const bb=[inverse(b[0],ring)];
 for(let i=1;i<L;i++) {
   let x=0n;
   for(let k=1;k<=i;k++)x+=b[k]*bb[i-k];
   bb.push(mod(-bb[0]*x,ring));
 }
 const f=conv(a,bb,L,ring), ladder=[f];
 assert.equal(f[0]%p,mod(-inverse(7n,p),p));assert.equal(f[1]%p,1n);
 function compose(a,b) {
   let c=Array(L).fill(0n);
   for(let i=L-1;i>=0;i--){
      c=conv(c,b,L,ring);c[0]=mod(c[0]+a[i],ring);
   }
   for(let i=2;i<L;i++)assert.equal(c[i]%pow(i-1),0n);
   return c;
 }
 for(let t=2n;t<ring;t*=2n)ladder.push(compose(ladder.at(-1),ladder.at(-1)));
 function get(y,n) {
   n=mod(n,ring);
   let i=0;
   while(n) {
      if(n&1n){
         let z=0n;
         for(let k=L-1;k>=0;k--)z=mod(z*y+ladder[i][k],ring);
         y=z;
      }
      n>>=1n;i++;
   }
   return y;
 }
 function derivative(y,n) {
   n=mod(n,ring);let i=0,d=1n;
   while(n){
     if(n&1n){
       let value=0n, deriv=0n;
       for(let k=L-1;k>=0;k--){deriv=mod(deriv*y+value,ring);value=mod(value*y+ladder[i][k],ring);}
       y=value;d=mod(d*deriv,ring);
     }
     n>>=1n;i++;
   }
   return d;
 }
 return {get,derivative,ring,coeffSlots:ladder.length*L,coeffDigits:M,levels:ladder.length};
}
function next(u,v,M){
 const D=mod(v-u,M),F=mod((u-1n)*D-1n,M),I=inverse(F,M);
 return [mod(1n+2n*I,M),mod(2n*v*D*I,M),D,F];
}


function setup(K,maxR){
  const M=pow(K),clock=phaseMap(K);let u=1n,v=mod(20000n,M),e=0,t=1;
  while(!(e>=K&&u%p===0n)){
    const [a,b,d]=next(u,v,M);const r=val(d,p,K);assert.ok(r<K);e+=r;u=a;v=b;t++;
  }
  assert.equal(v,0n);
  const y=u/p;
  let n=0n;const rows=[];
  for(let r=1;r<=maxR;r++){
    const s=pow(r-1);
    if(r>1){
      const ar=Array.from({length:11},(_,i)=>n+BigInt(i)*pow(r-2)).filter(i=>clock.get(y,i)%s===0n);
      assert.equal(ar.length,1);n=ar[0];
    }
    const yy=clock.get(y,n); assert.equal(yy%s,0n);
    rows.push({r,n,s,input:BigInt(t)+3n*n,unit:mod(-yy/s,pow(4))});
  }
  return {y,t,e,rows,clock};
}
const S=setup(14,9), m=pow(10), stride=pow(3);
const getF=z=>{const v=S.clock.get(stride*z,stride);assert.equal(v%stride,0n);return mod(v/stride,m);};
const A0=getF(0n),B0=mod(S.clock.derivative(0n,stride),m),C0=mod(getF(1n)-A0-B0,m);
const z0=mod(S.clock.get(S.y,S.rows[3].n)/stride,m);
function jump(z,n){
 const d=B0-1n, dn=mod(n*d,m), d2=mod(d*d,m);
 const affine=z*(1n+dn+n*(n-1n)/2n*d2)+A0*(n+n*(n-1n)/2n*d+n*(n-1n)*(n-2n)/6n*d2);
 const q=n*z*z+z*A0*n*(n-1n)+A0*A0*n*(n-1n)*(2n*n-1n)/6n;
 return mod(affine+C0*q,m);
}
for(const z of [0n,1n,-1n,2n,11n,17n,27369n,z0])for(const n of [0n,1n,2n,3n,11n,121n,999n,1234567n]) {
 const Z=S.clock.get(mod(z,m)*stride,n*stride);
 assert.equal(Z%stride,0n);assert.equal(jump(z,n),Z/stride);
}
const endpoints=S.rows.filter(x=>x.r>=4).map(x=>{
  const l=(x.n-S.rows[3].n)/stride;
  const z=jump(z0,l),d=pow(x.r-4);
  assert.equal(z%d,0n);assert.equal(mod(-z/d,pow(4)),x.unit);
  return {r:x.r,input:x.input,z,unit:x.unit,l,actualDepth:4+val(z,p,10)};
});
for(let tt=1,u=1n,v=mod(20000n,pow(14));tt<S.t;tt++){
 let z=next(u,v,pow(14));assert.ok(val(z[2],p,14)<3);[u,v]=z;
}
const out={bootstrap:{y:S.y,t:S.t,e:S.e},z0,A:A0,B:B0,C:C0,vC:val(C0,p,10),evals:64,endpoints,firstHits:S.rows};

console.log(JSON.stringify(out,(_,v)=>typeof v==='bigint'?v.toString():v,2));
