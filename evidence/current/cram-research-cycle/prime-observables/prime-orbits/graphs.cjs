'use strict';
const assert = require('node:assert/strict');
const mod=(x,p)=>((x%p)+p)%p;
function graph(p){
  const inv=Array(p).fill(0);inv[1]=1;
  for(let i=2;i<p;i++){
    for(let j=1;j<p;j++)if(BigInt(i)*BigInt(j)%BigInt(p)===1n){inv[i]=j;break;}
    assert.notEqual(inv[i],0);
  }
  // Infinity has index p; at a true pole the scale reset sends it to -1.
  const edges=Array.from({length:p+1},(_,z)=>{
    if(z===p)return p-1;
    const d=mod(1-z-z*z,p), n=mod(1-z+z*z,p);
    if(d===0){assert.notEqual(n,0);return p;}
    return n*inv[d]%p;
  });
  const rotates=z=>{
    let seen=new Map(),walk=[];
    while(!seen.has(z)){seen.set(z,walk.length);walk.push(z);z=edges[z]}
    return {pre:walk.slice(0,seen.get(z)),cycle:walk.slice(seen.get(z))};
  };
  const roots=edges.slice(0,p).flatMap((z,i)=>z===p?[i]:[]);
  const reset=rotates(p);
  const back=reset.pre.length===0;
  const count=edges.filter((_,z)=>{const a=rotates(z);return [...a.pre,...a.cycle].includes(p)}).length;
  return {p,roots,reset,back,count};
}
const primes=Array.from({length:196},(_,i)=>i+5).filter(n=>!Array.from({length:n-2},(_,i)=>i+2).some(d=>n%d===0));
const gs=primes.map(graph);
assert.deepEqual(gs.find(a=>a.p===11).reset.cycle,[11,10,3]);
assert.deepEqual(gs.find(a=>a.p===29).reset.cycle,[29,28,3,2,11,10,13,19,17,5]);
assert.deepEqual(gs.find(a=>a.p===13).reset,{pre:[13],cycle:[12,3,10,0,1]});
assert.ok(gs.every(a=>a.p===5||((a.p%5===2||a.p%5===3)===!a.roots.length)));
console.log(JSON.stringify(gs));
