"use strict";
const assert=require("node:assert/strict");
const bounds=require("./separable-receipt.json"), cross=require("./separable-cross-check.json"),
 alias=require("./energy-alias-receipt.json"), window=require("./denominator-window-receipt.json");
const W=1n<<164n;
for(let i=0;i<2;i++){
 const [l,h]=cross[i].separable96.map(BigInt), f=cross[i].full260;
 assert.deepEqual(cross[i].separable96,bounds.result[0].targets[i]);
 assert(BigInt(f.lo)>=W*l&&BigInt(f.hi)<=W*h);
}
assert.deepEqual(alias.orbit,[1,15,152,120]);
for(const x of alias.slopes)assert.deepEqual(x.digitDifferences,[["2","3","3","2"],["8","6","2","9"]]);
const rhs=(11n**20n*998244353n**3n*2013265921n**3n*(1n<<96n))**4n;
for(const r of window){
 const d=r.widthNumerators.map(BigInt).reduce((a,b)=>a*b,1n);
 for(const [key,pow] of [["commonDen",4n],["separateDen",8n]]){
  const b=BigInt(r.withTwoSplitRings[key]);
  assert(b**pow*d<rhs&&(b+1n)**pow*d>=rhs);
 }
}
console.log("Independent enclosure containment, conserved alias digits, and strict norm thresholds passed.");
