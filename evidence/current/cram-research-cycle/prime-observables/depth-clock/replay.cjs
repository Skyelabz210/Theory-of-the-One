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

function returnLaw(p,L){
  const m=p*p, h=inverse(2n,m);
  let x=1n,j=-1n,dx=0n,dj=1n;
  const trace=[];
  for(let i=0;i<L;i++){
    const z=mod(j*inverse(x,m),m), q=mod(j*z,m), dq=mod(2n*z*dj-z*z*dx,m);
    [x,j,dx,dj]=[mod(h*(x-j-q),m),mod(h*(x-j+q),m),
                 mod(h*(dx-dj-dq),m),mod(h*(dx-dj+dq),m)];
    trace.push([x,j,dx,dj].map(String));
  }
  assert.equal(x%p,0n);
  const C=x/p,D=mod(dx,p),J=mod(j,p);
  return {C,D,J,A:mod(-C*inverse(J,p),p),B:mod(2n*D*inverse(J,p),p),trace};
}
function tag(q,p){
  const [d,j]=full(q.x);
  assert.ok(q.w>=2);
  const rho=10000n*p**BigInt(q.e)+d[1];
  assert.equal(rho%p,0n);
  return mod(rho/p*inverse(j[1],p),p);
}
function inspect(p,spacing){
  const law=returnLaw(p,spacing-1);
  const expected=p===11n?[8n,5n,10n,8n,1n]:[7n,0n,5n,16n,0n];
  assert.deepEqual([law.C,law.D,law.J,law.A,law.B],expected);
  let q={x:[2n,-1n,0n,0n],e:0,w:260}, prev=null, prediction=null, checks=0, hits=[];
  for(let t=0;t<601;t++){
    const next=step(q,p);
    if(next.beta){
      const H=tag(q,p);
      assert.equal(H===0n,next.beta>=2);
      if(prev){
        assert.equal(t-prev.t,spacing);
        if(prev.eAfter>=2){
          assert.equal(H,prediction);checks++;
        }
      }
      if(p===11n)assert.equal(next.beta>=2,(t-5)%33===0);
      if(p===29n&&t>=25)assert.equal(next.beta,1);
      hits.push([t,next.beta,Number(H)]);
      if(next.e>=2){
        if(prediction===null){
          const entry=p===11n?0n:17n;
          assert.equal(H,entry);prediction=entry;
        }
        prediction=mod(law.A+law.B*prediction,p);
      }
      prev={t,eAfter:next.e};
    }
    q=next;
  }
  assert.equal(hits[0][0],5);
  return {p:Number(p),law,checks,lastInput:600,hits,retained:q.w};
}
function oneShort(p,spacing,a,b){
  return [a,b].map(h=>{
    let x=-p*h, q={x:[2n*x,-x,0n,1n],e:2,w:20};
    assert.equal(tag(q,p),h);
    for(let i=0;i<spacing;i++){q=step(q,p);assert.equal(q.beta,i===0?1:0);}
    return {H:Number(h),nextH:Number(tag(q,p)),nextDepth:step(q,p).beta};
  });
}
const cross=oneShort(11n,3,3n,1n), erase=oneShort(29n,10,1n,2n);
assert.ok(cross[0].nextDepth>=2&&cross[1].nextDepth===1);
assert.deepEqual(erase.map(x=>x.nextH),[16,16]);
function exhaust(p,spacing){
  const {A,B}=returnLaw(p,spacing-1);
  let cases=0;
  for(const e of [2,3,4])for(const j of [-2n,-1n,1n,2n])for(let H=0n;H<p;H++){
    const x=-p*j*H-p*p;
    let q={x:[2n*x,-x,0n,j],e,w:22};
    assert.equal(tag(q,p),H);
    for(let i=0;i<spacing;i++){q=step(q,p);assert.ok(i===0?q.beta>0:q.beta===0);}
    assert.equal(tag(q,p),mod(A+B*H,p));cases++;
  }
  return cases;
}
console.log(JSON.stringify({reducedCases:exhaust(11n,3)+exhaust(29n,10),samples:[inspect(11n,3),inspect(29n,10)],cross,erase},(_,x)=>typeof x==='bigint'?String(x):x));
