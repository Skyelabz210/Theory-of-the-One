"use strict";
const assert=require("node:assert/strict");
const first=require("./first-lift-receipt.json"),second=[1,2].map(i=>{const read=f=>require("node:fs").readFileSync(require("node:path").join(__dirname,"mode-"+i,f+".txt"),"utf8").trim();return {coeffs:[0,1,2,3].map(j=>read("coordinate-"+j)),denom:read("denominator")};}), ref=require("./directed-reference.json");
const W=1n<<512n, ratio=1n<<252n;
const fl=(x,d)=>x/d-(x<0n&&x%d!==0n?1n:0n), ce=(x,d)=>-fl(-x,d);
function root(n){
 let a=1n<<BigInt((n.toString(2).length+1)>>1);
 for(;;){const b=(a+n/a)/2n;if(b>=a)return a;a=b;}
}
const r0=root(2n*W*W), r=[r0,r0+1n];
const a=[root((2n*W+r[0])*W),root((2n*W+r[1])*W)+1n];
const ra=[fl(r[0]*a[0],W),ce(r[1]*a[1],W)];
const basis=[[W,W],r,a,ra];
function enclosure(x){
 const d=BigInt(x.denom), b=[0n,0n];
 assert(d>0n);
 x.coeffs.map(BigInt).forEach((k,j)=>{
  b[0]+=k*basis[j][k>=0n?0:1];b[1]+=k*basis[j][k>=0n?1:0];
 });
 return [fl(b[0],d*ratio),ce(b[1],d*ratio)];
}
for(const [i,rows] of [first,second].entries())for(const [j,x] of rows.entries()){
 const [a,b]=enclosure(x);
 assert(a>=BigInt(ref[i][j].lo)&&b<=BigInt(ref[i][j].hi));
 console.log(JSON.stringify({collision:i+1,mode:j===0?[3,3]:[-1,1],dyadic260:[String(a),String(b)]}));
}
