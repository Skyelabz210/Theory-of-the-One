"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs");
const first=JSON.parse(fs.readFileSync(process.argv[2],"utf8"));
const second=JSON.parse(fs.readFileSync(process.argv[3],"utf8"));
const strict=(a,b)=>BigInt(a.hi)<BigInt(b.lo);
assert.deepEqual(first.map(r=>r.N),[8,16,32]);
assert.deepEqual(second.map(r=>r.N),[8,16,32]);
for(const ring of [first,second]){
 assert.equal(ring.reduce((n,r)=>n+r.comparisons,0),351);
 assert.equal(ring.reduce((n,r)=>n+r.stateComparisons,0),108864);
 for(const r of ring)for(const [i,w] of r.out[0].lane.entries())if(i>=6&&i<12)assert.equal(w,"0");
}
for(let i=1;i<first.length;i++)for(const a of [0,3,6])for(const k of ["peaks","integrals"])
 assert(strict(first[i][k][a],first[i-1][k][a]));
for(const r of first)for(const a of [0,3]){
 assert(strict(r.peaks[a],r.peaks[a+1]));
 assert(strict(r.peaks[a],r.peaks[a+2]));
}
for(let i=1;i<first.length;i++) assert(strict(first[i-1].peaks[1],first[i].peaks[1]));
console.log("Off-axis stress, omitted cross stress, and vorticity interval assertions passed.");
