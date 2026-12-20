"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs");
const source=fs.readFileSync(process.argv[2],"utf8");
function patch(src,old,next){assert.equal(src.split(old).length,2,old);return src.replace(old,next);}
let code=patch(source,"const i=pw(z,n/4n)","z=pw(z,BigInt(process.env.CRAM_GALOIS_POWER??1));\n const i=pw(z,n/4n)");
code=patch(code,"end=N2/32","end=N2/64");
code=patch(code,"if(k!==0&&k<begin)continue;","/* retain phase control at every time */");
const out={};
for(const ring of ["first","second"]){
 const rows=[];
 for(const k of [1,3,5,7]){
  new Function("process","console",code)({env:{CRAM_MOD_ONLY:"1",CRAM_GALOIS_POWER:k,CRAM_SPLIT_PRIME:ring},argv:["node","galois","16"]},{log:x=>{
   const r=JSON.parse(x)[0];assert.equal(r.N,16);
   rows.push([k,r.out.map(t=>[t.k,t.lane[0],t.lane[3]])]);
  }});
 }
 const counts=Array.from({length:5},(_,t)=>[1,2].map(j=>new Set(rows.map(r=>r[1][t][j])).size));
 assert.deepEqual(counts,[[1,1],[4,4],[4,4],[4,4],[4,4]]);
 out[ring]={counts,rr:rows};
}
console.log(JSON.stringify(out));
