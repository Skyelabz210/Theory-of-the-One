'use strict';
const assert = require('node:assert/strict');
const mod=(x,m)=>(x%m+m)%m;
function inverse(x,m){
  let a=mod(x,m),b=m,u=1n,v=0n;
  while(b){const q=a/b;[a,b]=[b,a%b];[u,v]=[v,u-q*v]}
  assert.equal(a,1n);return mod(u,m);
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


class ReflectedRead {
  constructor(p,w,{x=1n,j=0n,e=0}={}){
    assert.ok(e>=0 && w>=1);
    Object.assign(this,{p,w,e,t:0,m:p**BigInt(w),N:p**BigInt(w+1),a:null,raw:[x,j]});
    this.h=inverse(2n,this.N);
    this.poles=0;
  }
  bg(){
    return this.e>=this.w+1?0n:mod(10000n*this.p**BigInt(this.e),this.N);
  }
  liftProduct(divisible,unit){
    // A p-multiple can be multiplied by a unit known one digit less.
    assert.equal(divisible%this.p,0n);
    return this.p*mod(divisible/this.p*unit,this.m);
  }
  source(){
    // Within a segment use normalized coordinates X,J and amplitude a.
    if(this.a===null) return {a:1n,X:this.raw[0],J:this.raw[1],lambda:this.bg()};
    return {a:this.a,X:this.X,J:this.J,lambda:this.lambda};
  }
  fields(){
    const {a,X,J}=this.source(), x=mod(a*X,this.m), j=mod(a*J,this.m);
    return [mod(2n*x,this.m),mod(-x,this.m),0n,j];
  }
  advance(){
    const {a,X,J,lambda}=this.source();
    const {m,N,p,h}=this, R=mod(lambda-X,N), v=val(R,p,this.w+1);
    if(v===0){
      const g=mod(J*J*inverse(2n*R,N),N), s=mod(h*(X-J),N);
      if(this.a===null) this.raw=[mod(s+g,N),mod(s-g,N)];
      else [this.X,this.J]=[mod(s+g,N),mod(s-g,N)];
      this.t++;
      return [0,mod(a*g,m)];
    }
    const j=mod(a*J,m);
    if(v!==1 || j%p===0n) throw Error('outside the simple reflected pole chart');
    const g=mod(a*J*J*inverse(2n*(R/p),m),m);
    const diff=mod(a*(X-J),m), S=p*diff;
    const nextA=mod(S*h+g,m), nextInv=inverse(nextA,m);
    this.e++;this.t++;this.poles++;
    // New normalized state is (1,-1 + S/a'), with S a p-multiple.
    this.a=nextA;this.X=1n;
    this.J=mod(-1n+this.liftProduct(S,nextInv),N);
    this.lambda=this.liftProduct(this.bg(),nextInv);
    this.raw=null;
    return [1,g];
  }
}
function referenceFlux(q,p,beta,m){
  const [d,j]=full(q.x), R=10000n*p**BigInt(q.e)+d[1];
  const r=val(R,p,q.w), factor=p**BigInt(r), num=p**BigInt(beta)*j[1]**2n;
  assert.equal(num%factor,0n);
  return mod(num/factor*inverse(2n*(R/factor),m),m);
}
function matched(){
  const p=29n, cs=[6,32].map(w=>new ReflectedRead(p,w));
  let q={x:[2n,-1n,0n,0n],e:0,w:200};
  let fieldChecks=0, fluxChecks=0, scaleChecks=0;
  for(let t=0;t<=1500;t++){
    for(const c of cs){
      assert.deepEqual(c.fields(),q.x.map(v=>mod(v,c.m)));fieldChecks+=4;
      assert.equal(c.e,q.e);scaleChecks++;
    }
    if(t===1500)break;
    const next=step(q,p);
    for(const c of cs){
      const [beta,g]=c.advance();
      assert.equal(beta,next.beta);
      assert.equal(g,referenceFlux(q,p,beta,c.m));fluxChecks++;
    }
    q=next;
  }
  for(const c of cs)assert.equal(c.poles,150);
  return {fieldChecks,fluxChecks,scaleChecks,refereeRetained:q.w,
          charts:cs.map(c=>({width:c.w,steps:c.t,poles:c.poles,scale:c.e}))};
}
const negative=new ReflectedRead(11n,6,{x:-33n,j:1n,e:2});
for(let i=0;i<3;i++)negative.advance();
assert.equal(negative.poles,1);
assert.throws(()=>negative.advance(),/outside the simple reflected pole chart/);
const p=29n,w=6,M=p**BigInt(w);
const first=new ReflectedRead(p,w,{x:-p,j:1n,e:w+1});
const second=new ReflectedRead(p,w,{x:-p-M,j:1n,e:w+1});
assert.deepEqual(first.fields(),second.fields());
const [r,g1]=first.advance(),[s,g2]=second.advance();
assert.equal(r,1);assert.equal(s,1);
assert.equal(val(g2-g1,p,w),w-1);
console.log(JSON.stringify({positive:matched(),negative:{p:11,firstRefusedInput:negative.t},oneShort:{p:29,targetWidth:w,separatesDigit:w,g1:String(g1),g2:String(g2)}}));
