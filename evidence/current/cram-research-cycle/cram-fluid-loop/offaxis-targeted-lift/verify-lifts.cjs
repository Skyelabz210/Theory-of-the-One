"use strict";
const assert=require("node:assert/strict");
const a=require("./per-cell-receipt.json"),b=require("./grouped-receipt.json");
assert.equal(a.digits,2385);assert.equal(b.digits,785);assert.equal(b.normClasses,21);assert.equal(b.normDigits,19);
assert.equal(b.initialNormPoles,2);assert.equal(b.outputNormPoles,4);
for(let i=0;i<2;i++){
 assert.equal(a.encoded[i].denominatorMultiplier,b.encoded[i].denominatorMultiplier);
 for(let j=0;j<2;j++){
  const [x,y]=[a,b].map(r=>r.encoded[i]);
  assert.equal(BigInt(x.coefficients[j])*BigInt(y.clearingFactor),BigInt(y.coefficients[j])*BigInt(x.clearingFactor));
 }
}
console.log("Both exact observable lifts agree, with 21 authenticated norm classes.");

const audit=require("./real-enclosure.json"), W=1n<<260n, root=2n*W*W;
let r=2n*W;
for(;;){const z=(r+root/r)/2n;if(z>=r)break;r=z;}
const floor=(x,d)=>x/d-(x<0n&&x%d!==0n?1n:0n), ceil=(x,d)=>-floor(-x,d);
for(let i=0;i<2;i++){
 const value=b.encoded[i], [x,y]=value.coefficients.map(n=>-BigInt(n));
 const d=BigInt(value.clearingFactor)*BigInt(value.denominatorMultiplier);
 const lo=floor(x*W+y*(y<0n?r+1n:r),d), hi=ceil(x*W+y*(y<0n?r:r+1n),d);
 assert.equal(String(lo),audit[i].lo);assert.equal(String(hi),audit[i].hi);
 assert(lo>=BigInt(audit[i].comparator.lo)&&hi<=BigInt(audit[i].comparator.hi));
}
console.log("Both exact reconstructions are inside the independent real full-stencil enclosure.");
