"use strict";
const assert=require("node:assert/strict");
const mod=(x,p=11n)=>(x%p+p)%p;
const inv=(x)=>{for(let y=1n;y<11n;y++)if(mod(x*y)===1n)return y;throw Error("nonunit");};
const C=[1n,0n,-1n,0n],S=[0n,1n,0n,-1n];
const poles=[];
for(let x=0;x<8;x++)for(let y=0;y<8;y++){
 const nr=256n+3n*(C[x%4]+C[y%4]);
 if(mod(nr)!==0n)continue;
 assert.equal(nr,253n);assert.notEqual(mod(nr,121n),0n);
 // Baseline J=ρv, and v is integral in the prime-11 phase ring.
 // Both launch variants coincide on 8² (sin θ=1). This correction is
 // (sin 2X, sin 2Y)/256; it leaves exactly one nonzero momentum mod 11.
 const inv256=inv(256n), j=S[x%4]*inv256, k=S[y%4]*inv256;
 assert.equal(Number(j!==0n)+Number(k!==0n),1);
 const rhoDiv11=mod(23n*inv256);
 const scaledRest=mod(-(j*j+k*k)*inv(2n*rhoDiv11));
 assert.equal(scaledRest,9n);
 poles.push([x,y]);
}
assert.equal(poles.length,16);
console.log(JSON.stringify({poles, restValuation:-1, scaledRestMod11:9}));
