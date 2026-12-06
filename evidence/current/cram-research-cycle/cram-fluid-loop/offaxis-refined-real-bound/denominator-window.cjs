"use strict";
const r=require("./separable-receipt.json");
const W=1n<<96n,M11=11n**20n,M3=M11*998244353n**3n*2013265921n**3n;
const mul11=(x,y)=>{
 const m=t=>(t%11n+11n)%11n,w=Array(7).fill(0n);
 for(let i=0;i<4;i++)for(let j=0;j<4;j++)w[i+j]+=x[i]*y[j];
 for(let k=6;k>=4;k--){w[k-4]+=w[k];w[k-2]-=3n*w[k];}
 return w.slice(0,4).map(m);
};
const x=[0n,4n,0n,1n],x2=mul11(x,x),x3=mul11(x2,x),x4=mul11(x3,x);
if(String(x2)!=="5,0,2,0"||String(x3)!=="0,0,0,7"||String(x4)!=="7,0,8,0"||4n*2n*7n%11n!==1n)throw Error("basis");
function strictLimit(rhs,den,pow){
 const ok=x=>x**BigInt(pow)*den<rhs;
 let b=1n;while(ok(b))b*=2n;
 let a=0n;while(b-a>1n){const m=(a+b)/2n;if(ok(m))a=m;else b=m;}
 if(!ok(a)||ok(a+1n))throw Error("strict threshold");
 return String(a);
}
const out=[0,1].map(i=>{
 const delta=r.result.map(x=>{const [a,b]=x.targets[i].map(BigInt);return b-a;});
 const product=delta.reduce((a,b)=>a*b,1n);
 const bound=M=>{const rhs=(M*W)**4n;return {commonDen:strictLimit(rhs,product,4),separateDen:strictLimit(rhs,product,8)};};
 return {mode:i===0?[3,3]:[-1,1],widthNumerators:delta.map(String),prime11:bound(M11),withTwoSplitRings:bound(M3)};
});
console.log(JSON.stringify(out));
