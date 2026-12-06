'use strict';
const assert=require('node:assert/strict');
const D=4267,K=320, widths=[2,3,5,7,11,13];
const mod=(x,p)=>(x%p+p)%p;
const sign=u=>u%2?-1:1;
// Independently get literal ordinary-crank signs by conditioning on the number of ones.
function ordinary(N){
  const without=Array(N+1).fill(0n),counts=Array(N+1).fill(0n);
  without[0]=counts[0]=1n;
  for(let k=2;k<=N;k++){
    for(let n=k;n<=N;n++)without[n]+=without[n-k];
    for(let n=k;n<=N;n++)counts[n]+=BigInt(sign(k))*without[n-k];
  }
  for(let u=1;u<=N;u++){
    const a=Array(N-u+1).fill(0n);a[0]=1n;
    for(let v=2;v<=N-u;v++)for(let n=v;n<=N-u;n++)a[n]+=BigInt(v>u?-1:1)*a[n-v];
    for(let n=u;n<=N;n++)counts[n]+=BigInt(sign(u))*a[n-u];
  }
  return counts;
}
function eulerPass(a,p,oddOnly){
  for(let j=1;j<=D;j+=oddOnly?2:1)
    for(let n=D;n>=j;n--)a[n]=a[n]>=a[n-j]?a[n]-a[n-j]:p+a[n]-a[n-j];
}
const literal=ordinary(64);assert.equal(literal[1],-1n);
const expect=Array(D+1).fill(0);
for(let k=-100;k<=100;k++){
 const n=Number(BigInt(k)*BigInt(3*k+1)/2n);if(n<=D)expect[n]=6*k+1;
}
const row=widths.map(p=>{
 let a=new Int16Array(D+1);a[0]=1;
 eulerPass(a,p,false);eulerPass(a,p,true);eulerPass(a,p,true);
 for(let n=0;n<literal.length;n++)assert.equal(a[n],Number(((literal[n]-BigInt(n===1?2:0))%BigInt(p)+BigInt(p))%BigInt(p)));
 eulerPass(a,p,false);eulerPass(a,p,false);
 for(let n=0;n<=D;n++)assert.equal(a[n],mod(expect[n],p));
 return Array.from({length:K+1},(_,m)=>{
  const v=m%6===1?m:m%6===5?-m:0;
  const want=mod(4*v,p);
  const actual=v===0?0:mod(4*a[Number((BigInt(v)**2n-1n)/24n)],p);
  assert.equal(actual,want);return actual;
 });
});
const indices=row[0].map((_,i)=>i),nonzero=indices.filter(i=>i%6===1||i%6===5).length;
const window=4*K,L=30030;assert.ok(2*window<L);
for(let m of indices){
 const signed=m%6===1?4*m:m%6===5?-4*m:0;
 assert.ok(Math.abs(signed)<=window);
 assert.ok(row.every((v,j)=>v[m]===mod(signed,widths[j])));
}
const signs=indices.map(m=>m%6===1?4*m:m%6===5?-4*m:0);
const lanes=indices.map(m=>row.map(v=>v[m]));
const index=319,truth=signs[index],alter=truth-420;
assert.equal(truth,1276);assert.ok(Math.abs(alter)<=window);assert.equal(alter%4,0);
assert.ok([2,3,5,7].every(p=>mod(truth,p)===mod(alter,p)));
assert.notEqual(mod(truth,11),mod(alter,11));
console.log(JSON.stringify({D,K,moduli:widths,nonzero,lanes,signs,alias:[index,truth,alter],integerProductLaneChecks:(D+1)*6,ordinaryPartitionPrefixDegree:64,ordinaryLaneChecks:65*6,modeLaneChecks:(K+1)*6,firstModes:[1,5,7,11,13,17,19].map(m=>[m,...row.map(v=>v[m])])}));
