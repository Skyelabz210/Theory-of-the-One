"use strict";
const assert=require('node:assert/strict');
const receipt=require('./receipt.json');
const modes=['baseline','prepared','continuity'];
receipt.firstPrimeReal=Object.fromEntries(modes.map(m=>[m,require('./receipts/'+m+'.json')]));
const resolved=(a,b)=>BigInt(a.hi)<BigInt(b.lo);
const abs=({lo,hi})=>{
 const a=BigInt(lo),b=BigInt(hi);
 if(b<0n)return {lo:String(-b),hi:String(-a)};
 if(a>=0n)return {lo,hi};
 return {lo:'0',hi:String(-a>b?-a:b)};
};
const r=receipt.firstPrimeReal;
for(const [j,i] of [['first',3],['last',2]])assert(resolved(abs(r.baseline.audit[i-1][0][j]),abs(r.baseline.audit[i][0][j])));
for(const m of modes){
 const read=r[m];assert.deepEqual(read.raw.map(x=>x.N),[8,16,32,64]);
 assert.deepEqual(read.raw.map(x=>x.samples.length),[2,5,17,65]);
 assert.deepEqual(receipt.secondPrimeCounts[m].map(x=>x.comparisons),[2,5,17]);
 for(let i=1;i<4;i++){
  for(const k of ['peak','integral']){
   assert(resolved(read.audit[i][1][k],read.audit[i-1][1][k]));
   if(m==='baseline')assert(resolved(read.audit[i][0][k],read.audit[i-1][0][k]));
  }
  for(const j of [0,1])assert(resolved(abs(read.audit[i][0].vor[j]),abs(read.audit[i-1][0].vor[j])));
 }
}
for(let i=0;i<4;i++)for(const k of ['peak','integral']){
 const [a,b]=[r.prepared.audit[i][0][k],r.baseline.audit[i][0][k]];
 assert(i<2?resolved(a,b):resolved(b,a));
}
for(let j=0;j<2;j++)for(let k=0;k<2;k++) {
 const [a,b]=[r.prepared.raw[0].samples[j].errors[k],r.continuity.raw[0].samples[j].errors[k]];
 assert(!resolved(a,b)&&!resolved(b,a));
}
for(let i=0;i<4;i++)for(const k of ['peak','integral']){
 const a=r.continuity.audit[i][0][k],b=r.baseline.audit[i][0][k];
 assert(resolved(a,b));
 if(i>0)assert(resolved(a,r.continuity.audit[i-1][0][k]));
}
assert.equal(receipt.poleControl.poles.length,16);
assert.equal(receipt.poleControl.restValuation,-1);
assert.equal(receipt.poleControl.scaledRestMod11,9);
console.log('Directed error, held-out modular coverage and pole controls passed.');
