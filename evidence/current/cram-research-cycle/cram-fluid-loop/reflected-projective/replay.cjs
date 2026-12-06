'use strict';
const assert = require('node:assert/strict');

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


function project(width,H) {
  const p=11n,m=p**BigInt(width), obs=p**BigInt(7);
  // t=1: x=j=1/2, b=10000. Normalize only the candidate.
  let u=1n,v=mod(20000n,m), x=1n,j=1n,b=20000n,e=0;
  let q={x:[2n,-1n,0n,0n],e:0,w:1100}; q=step(q,p);
  const amp=new Factored(p,width,1); amp.advance();
  const guard=new Factored(p,11,width); guard.advance();
  let firstRefusal=null, firstByDepth={}, firstPhysicalPole=null,matched=0,counts={},beyond=0,oldPoleRead=null,aliases=[];
  for(let t=1;t<=H;t++){
    assert.equal(mod(x-j*u,m),0n);assert.equal(mod(b-j*v,m),0n);
    assert.notEqual(j%p,0n);
    // Independent homogeneous map; all three coordinates use one gauge.
    const D=mod(b-x,obs), P=mod((x-j)*D,obs), Q=mod(j*j,obs);
    const x1=mod(P+Q,obs),j1=mod(P-Q,obs),b1=mod(2n*b*D,obs);
    const r=val(D,p,7), gRatio=mod(Q*inverse(j1,m),m);
    assert.ok(r<7);
    if(r){
      if(firstPhysicalPole===null)firstPhysicalPole=t;
      if(firstByDepth[r]===undefined)firstByDepth[r]=t;
      counts[r]=(counts[r]??0)+1;
      if(r>=width)beyond++;
    }
    // Candidate has only two width-k ratios; no t, depth or e enters the update.
    const V=mod(v-u,m), C=mod((u-1n)*V-1n,m), chi=inverse(C,m);
    assert.equal(chi,gRatio);
    const u1=mod(1n+2n*chi,m), v1=mod(2n*v*V*chi,m);
    if(!firstRefusal){const a=amp.advance();if(a.reason){firstRefusal={input:t,output:t+1,reason:a.reason};}}
    if(t===1556||t===21521){
      const Pm=p**BigInt(guard.w), [_,d,__,j0]=guard.fields(Pm), x0=mod(-d,Pm), bg=mod(10000n*p**BigInt(guard.e),Pm);
      const B=p**BigInt(r), c=2n;
      function local(s){
        const x=mod(s*x0,Pm), j=mod(s*j0,Pm), R=mod(bg-x,Pm);
        assert.equal(val(R,p,guard.w),r);
        assert.equal(mod(x*inverse(j,m),m),u);
        assert.equal(mod(bg*inverse(j,m),m),v);
        return mod(j*j*inverse(2n*(R/B),p),p);
      }
      const before=local(1n), after=local(c);assert.equal(after,2n*before%p);assert.notEqual(before,after);
      aliases.push({input:t,depth:r,rawPressureBase11Digits:[Number(before),Number(after)]});
    }
    const guarded=guard.advance(); assert.ok(!guarded.reason); assert.equal(guarded.r,r);
    assert.equal(mod(guarded.g-chi*guard.fields(m)[3],m),0n);
    if(t<=2400){
      const nxt=step(q,p);
      assert.equal(nxt.beta,r); assert.equal(e,q.e); assert.equal(e+r,nxt.e);
      assert.equal(mod(q.x[1]+u*q.x[3],m),0n);
      assert.equal(mod(10000n*p**BigInt(q.e)-v*q.x[3],m),0n);
      assert.equal(mod(refFlux(q,p,nxt.beta,m)-chi*nxt.x[3],m),0n);
      q=nxt;matched++;
    }
    if(r===5&&oldPoleRead===null)oldPoleRead={input:t,chi:chi.toString(),sourceDensityResidue:V.toString()};
    [u,v]=[u1,v1];[x,j,b]=[x1,j1,b1];e+=r;
  }
  return {width,horizon:H,firstRefusal,firstPhysicalPole,firstByDepth,counts,thresholdPoles:beyond,firstDepthFive:oldPoleRead,aliases,physicalChecks:matched,homogeneousChecks:H,wideAmplitudeComparisons:H,wideAmplitudeFinalWidth:guard.w};
}
const out=[project(4,50000),project(5,50000)];
console.log(JSON.stringify(out,null,2));
