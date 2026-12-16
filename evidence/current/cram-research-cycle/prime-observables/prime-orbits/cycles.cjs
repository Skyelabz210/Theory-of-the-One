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
function rec(p,seed,start,end,expectedBumps){
  let state={x:seed.map(BigInt),e:0,w:8}; const bumps=[];
  let t=0;for(;t<start;t++){state=step(state,p);if(state.beta)bumps.push([t,state.beta]);}
  assert.deepEqual(bumps,expectedBumps);
  const prefixWidth=state.w;
  state={...state,w:1,x:state.x.map(z=>mod(z,p))};
  const key=({x,e})=>[...x,e].join(',');
  const k=key(state), seen=new Set();
  for(;t<end;t++){
    assert.ok(!seen.has(key(state)));seen.add(key(state));state=step(state,p);assert.equal(state.beta,0);assert.equal(state.w,1);
  }
  assert.equal(key(state),k);
  return {seed,start,end,entry:k,prefixWidth,bumps};
}
function symmetric(p,spacing,depth){
  let q={x:[2n,-1n,0n,0n],e:0,w:100}, hits=[];
  for(let t=0;t<81;t++){
    const [d,j]=full(q.x), m=p**BigInt(q.w);
    assert.equal(mod(d[0]+2n*d[1],m),0n);assert.equal(mod(j[0],m),0n);
    const next=step(q,p);
    if(next.beta){
      const v=val(10000n*p**BigInt(q.e)+d[1],p,q.w);
      assert.equal(val(j[1],p,q.w),0);assert.equal(v,next.beta);
      assert.equal(mod(next.x[3],p),mod(next.x[1],p));
      hits.push([t,next.beta]);
    }
    q=next;
  }
  assert.deepEqual(hits[0],[5,depth]);
  for(let i=1;i<hits.length;i++)assert.equal(hits[i][0]-hits[i-1][0],spacing);
  let z=p-1n, trail=[];
  do {
    trail.push(Number(z));
    let d=mod(1n-z-z*z,p);
    if(!d)break;
    z=mod((1n-z+z*z)*inverse(d,p),p);
  } while(z!==p-1n && trail.length<Number(p));
  assert.equal(trail.length+1,spacing);
  return {p:Number(p),spacing,depth,trail,hits,retained:q.w};
}
console.log(JSON.stringify([
  symmetric(11n,3,2), symmetric(29n,10,1),
  rec(13n,[1,-1,0,0],3,63,[[2,1]]),
  rec(13n,[3,-2,0,0],8,68,[[7,1]]),
  rec(13n,[1,-1,1,0],2,62,[[1,1]]),
  rec(13n,[2,-1,0,0],2,5,[]),
  rec(19n,[12,-6,0,1],1,91,[[0,1]])
]));
