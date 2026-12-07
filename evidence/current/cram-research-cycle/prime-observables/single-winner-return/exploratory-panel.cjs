const assert=require('node:assert/strict');
'use strict';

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
  return {x,e:e+beta,w,beta,winners:beta?g.flatMap((v,i)=>v%p!==0n?[i]:[]):[],low:r,vel:s};
}

function classify(p,n){
 const seeds=[];
 function check(seed){
  let s={x:seed.map(BigInt),e:0,w:36}, winner=null;
  for(let t=0;t<30;t++){
    let v;try{v=step(s,p)}catch(e){return null;}
    if(winner&&v.beta){
      if(p===13n)return {seed,counter:true,winner,end:t};
      const gap=p===11n?3:10;
      assert.equal(t-winner.t,gap);
      const l=(winner.i+1)%3,r=(winner.i+2)%3;
      assert.ok(v.low[l]>0&&v.low[r]>0&&v.vel[l]===0&&v.vel[r]===0);
      return {seed,winner,end:t,outgoingWinners:v.winners,localDepths:v.low.map((k,i)=>Math.max(0,k-2*v.vel[i]))};
    }
    if(!winner&&v.beta&&v.winners.length===1){
      const i=v.winners[0],[d,j]=full(v.x),g=mod(j[(i+1)%3],p);
      assert.notEqual(g,0n);
      for(let k=0;k<3;k++){
        assert.equal(mod(d[(i+k)%3],p),mod([-2n*g,g,g][k],p));
        assert.equal(mod(j[(i+k)%3],p),mod([0n,g,-g][k],p));
      }
      winner={t,i,depth:v.beta,lead:d.map(x=>String(mod(x,p))),mom:j.map(x=>String(mod(x,p)))};
    }
    s=v;
  }
  if(winner&&p===13n)return {seed,winner,end:30};
 }
 for(let a=-n;a<=n;a++)for(let b=-n;b<=n;b++)for(let u=-n;u<=n;u++)for(let v=-n;v<=n;v++){
  if(a===b||u===0||v===0)continue;
  const out=check([a,b,u,v]);if(out)seeds.push(out);
  if(seeds.length>=180)return seeds;
 }
 return seeds;
}
const receipt=[11n,13n,29n].map(p=>{
 const a=classify(p,3), classes={};
 for(const x of a){assert.ok(!x.counter);const k=x.outgoingWinners?x.outgoingWinners.length+":"+x.outgoingWinners.map(j=>(j-x.winner.i+3)%3).join(","):"no-return";let v=classes[k]??={count:0,first:x};v.count++;}
 return {prime:String(p),records:a.length,classes};
});
console.log(JSON.stringify(receipt));