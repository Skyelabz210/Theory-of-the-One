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



class Graded {
  constructor(p,cap,target){
    Object.assign(this,{p,cap,target,t:0,e:0,w:cap,k:cap,a:1n,X:1n,J:0n,lambda:10000n});
  }
  pow(k){return this.p**BigInt(k)}
  fields(m){
    const x=mod(this.a*this.X,m), j=mod(this.a*this.J,m);
    return [mod(2n*x,m),mod(-x,m),0n,j];
  }
  plan(){
    if(this.t===0)return {r:0,initial:true,w1:this.w,k1:this.k};
    const {p,k,w,X,J,lambda}=this, N=this.pow(k), R=mod(lambda-X,N);
    const r=val(R,p,k);
    if(r===k)return {r,R,reason:'valuation unresolved'};
    if(r && J%p===0n)return {r,R,reason:'nonunit momentum at density pole'};
    const w1=r?Math.min(w,k-r):w;
    const k1=r?Math.min(this.cap,w1+r):k;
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
    const M=this.pow(w1), B=this.pow(r), N=this.pow(k1), h=inverse(2n,N);
    const g=mod(a*J*J*inverse(2n*(R/B),M),M);
    const S=B*mod(a*(X-J),M), a1=mod(h*S+g,M), inv=inverse(a1,M);
    const newE=this.e+r;
    assert.ok(k1<=w1+r && k1<=w1+newE);
    const b=newE>=k1?0n:mod(10000n*this.pow(newE),N);
    this.a=a1;this.X=1n;this.J=mod(-1n+S*inv,N);this.lambda=mod(b*inv,N);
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
function run(cap,target){
  const p=11n, c=new Graded(p,cap,target), m=p**BigInt(target);
  let q={x:[2n,-1n,0n,0n],e:0,w:670}, checked=0, poleCounts={}, first={}, depth3=[],
    maxK=0, poleLoss=0, baselineRefusal=null, classicWidth=cap, count=0;
  for(let t=0;t<=1700;t++){
    const beta=t===0?0:val(10000n*p**BigInt(q.e)+full(q.x)[0][1],p,q.w);
    if(beta){
      if(classicWidth-beta<target&&baselineRefusal===null)baselineRefusal=t+1;
      classicWidth-=beta;
    }
    assert.equal(c.e,q.e);
    assert.deepEqual(c.fields(m),q.x.map(v=>mod(v,m)));
    const before=c.w, k=c.k;maxK=Math.max(k,maxK);
    const next=c.advance();
    assert.equal(next.r,beta);
    if(next.reason){
      assert.equal(next.reason,'target below capacity gate');
      const B=p**BigInt(beta), R=next.R, delta=p**BigInt(k);
      const f=mod(c.a*c.J*c.J*inverse(2n*(R/B),m),m);
      const f1=mod(c.a*c.J*c.J*inverse(2n*((R+delta)/B),m),m);
      assert.equal(val(f1-f,p,target),k-beta);
      return {cap,target,steps:c.t,firstRefusedOutput:c.t+1,beta,
               widthBefore:before,normalizedBefore:k,guaranteed:next.w1,
               checked,scaleChecks:checked+1,fieldChecks:4*(checked+1),
               poles:count,poleCounts,first,depth3,maxK,poleLoss,baselineRefusal,
               refereeRetained:q.w,aliasFlux:[String(f),String(f1)]};
    }
    assert.equal(c.w,next.w1);
    assert.equal(next.g%m,refFlux(q,p,beta,m));checked++;
    if(beta){if(beta>=3)depth3.push([t,beta]);count++;poleCounts[beta]=(poleCounts[beta]||0)+1;
      if(first[beta]===undefined)first[beta]=t;poleLoss+=before-c.w;}
    q=step(q,p);
    assert.ok(q.w>=target);
  }
  throw Error('no refusal simulated');
}
const first=run(32,6),second=run(48,12);
assert.ok(first.poleCounts[3]>=1&&second.poleCounts[3]>=1);
console.log(JSON.stringify([first,second]));
