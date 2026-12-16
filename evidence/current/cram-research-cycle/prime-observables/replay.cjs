"use strict";
const assert=require("node:assert/strict");
function v(a,p,K){if(a===0n)return K;let n=0;while(a%p===0n){a/=p;n++;}return n;}
function mod(a,q){return (a%q+q)%q;}
function inv(a,q){let x=mod(a,q),y=q,u=1n,z=0n;while(y){const f=x/y;[x,y]=[y,x%y];[u,z]=[z,u-f*z];}assert.equal(x,1n);return mod(u,q);}
function pow(a,n,q){if(n<0){a=inv(a,q);n=-n;}let t=1n;while(n){if(n%2)t=mod(t*a,q);a=mod(a*a,q);n=Math.floor(n/2);}return t;}
let comparisons=0,sharp=0;
for(const p of [2n,3n,5n,7n,11n,13n]){
 const K=9,Q=p**BigInt(K);
 for(let w=1;w<=4;w++)for(const e of [-16,-13,-11,-9,-7,-5,-4,-3,-2,-1,1,2,3,4,5,7,9,11,13,16]){
  const pe=v(BigInt(e),p,K),pred=Math.min(K,w+pe+(p===2n&&w===1&&e%2===0?1:0));
  for(let u=1n;u<3n*p;u++)if(u%p){
   let min=K;
   for(let t=1n;t<=2n*p;t++){const got=v(mod(pow(u+p**BigInt(w)*t,e,Q)-pow(u,e,Q),Q),p,K);assert(got>=pred);min=Math.min(got,min);comparisons++;}
   assert.equal(min,pred);sharp++;
  }
 }
}
const F=(x,y)=>mod((x/5n)**5n*5n*inv(y/625n,125n),125n);
assert.deepEqual([[5n,625n],[30n,625n],[5n,3750n],[10n,625n]].map(([x,y])=>F(x,y)),[5n,5n,105n,35n]);
console.log(JSON.stringify({comparisons,sharp,nonfluidOutputs:[5,5,105,35]}));

function qNum(r,j){return r*r-3n*r*j+3n*j*j;}
function dif(r,j,u,t,p){const nn=qNum(r+u,j+t)*r-qNum(r,j)*(r+u);
 return nn===0n?1000:v(nn,p,1000)-v(6n*r*(r+u),p,1000);}
let whole=0,wholeSharp=0;
for(const p of [2n,3n,5n,11n])for(let r=1n;r<=3n*p;r++)for(let j=0n;j<=2n*p;j++){
 const R=v(r,p,1000),six=v(6n,p,1000),two=v(2n,p,1000);
 const f=(c,u)=>Math.min(c,u)+(p===2n&&c===u?1:0);
 for(let a=R+1;a<=R+2;a++)for(let b=1;b<=3;b++){
 const A=a+f(v(r*r-3n*j*j,p,1000),R+a)-six-2*R;
 const B=b+f(v(2n*j-r,p,1000),b)-two-R;
 const C=a+b+f(v(2n*j,p,1000),b)-two-2*R;
 const predict=Math.min(A,B,C);
 let observed=1000;
 for(let u=0n;u<=2n*p;u++)for(let t=0n;t<=2n*p;t++){
  const actual=dif(r,j,u*p**BigInt(a),t*p**BigInt(b),p);assert(actual>=predict);observed=Math.min(observed,actual);whole++;
 }
 assert.equal(observed,predict);wholeSharp++;
 }
}
console.log(JSON.stringify({wholePressureComparisons:whole,wholePressureSharpFibers:wholeSharp}));
