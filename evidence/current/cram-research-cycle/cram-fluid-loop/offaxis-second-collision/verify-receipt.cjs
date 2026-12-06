"use strict";
const assert=require("node:assert/strict");
const b=require("./receipt.json"),s=require("./receipt-weighted.json"),a=require("./receipt-comparison.json"), en=require("./real-enclosure.json");
assert.deepEqual(b.poleIndices,[3,5,12,60]);
assert.equal(b.densityHistogram[-1],21);assert.equal(b.densityHistogram[0],43);
assert.equal(s.lateNormDigits,342);assert.deepEqual(s.pressure.map(x=>x.digits),[3023,3033]);
assert.deepEqual(a.map(x=>x.allClassProductWidth),[11539,11539]);
assert(a.every(x=>x.naivePeriod17.every(y=>y==="0")));
const W=1n<<260n, root=2n*W*W;
let r=2n*W;
for(;;){const z=(r+root/r)/2n;if(z>=r)break;r=z;}
const floor=(x,d)=>x/d-(x<0n&&x%d!==0n?1n:0n), ceil=(x,d)=>-floor(-x,d);
for(let i=0;i<2;i++){
 const v=s.pressure[i].liveRead;
 assert.deepEqual(v,b.pressure[i].liveRead);
 const [a,beta]=v.coefficients.map(BigInt),d=BigInt(v.denominator);
 const lo=floor(a*W+beta*(beta<0n?r+1n:r),d),hi=ceil(a*W+beta*(beta<0n?r:r+1n),d);
 assert.equal(String(lo),en[i].lo);assert.equal(String(hi),en[i].hi);
 assert(lo>=BigInt(en[i].comparator.lo)&&hi<=BigInt(en[i].comparator.hi));
}
console.log("Both bounded algebraic reads agree with the independent real enclosure.");
