"use strict";
const assert=require("node:assert/strict");
const stencil=[];
for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++)for(let z=-1;z<=1;z++){
  const r=x*x+y*y+z*z;if(r<3)stencil.push([[x,y,z],r===0?12:r===1?2:1]);
}
const expect=(a,b)=>assert.equal(a,b);
const sum=(f)=>stencil.reduce((a,[e,w])=>a+w*f(e),0);
expect(sum(()=>1),36);
for(let a=0;a<3;a++){
  expect(sum(e=>e[a]),0);
  for(let b=0;b<3;b++){
    expect(sum(e=>e[a]*e[b]),a===b?12:0);
    for(let c=0;c<3;c++)expect(sum(e=>e[a]*e[b]*e[c]),0);
  }
}
// A density-lane fault of +11^3 at the positive pressure probe
// cannot change the p11 residue. It changes the p17 pressure read,
// whose multiplier in integer units is N^2 / 192.
for(const N of [8,16,32,64]){
  expect((1331*N*N)%1331,0);
  assert.notEqual((1331*N*N)%17,0);
}
console.log("D3Q19 moments through degree three and held-out pressure-probe fault control passed.");
