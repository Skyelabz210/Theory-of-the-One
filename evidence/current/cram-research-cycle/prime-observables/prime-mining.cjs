"use strict";
const assert=require("node:assert/strict");
function vp(x,p,W){let v=0;while(v<W&&x%p===0){x/=p;v++;}return v;}
function readPred(p,W,b){const P=BigInt(p);let out=0n;
 for(let s=0;2*s<W;s++)out+=(P-1n)*P**BigInt(2*W-3*s-2);
 const m=vp(b,p,W),pair=W>2*m?P**BigInt(2*W-4*m-2):0n;
 return [0,0,0].map((_,i)=>i===0?P**BigInt(2*W)-3n*out+3n*pair:i===1?3n*out-6n*pair:3n*pair);
}
let checked=0;
for(const [p,W,b] of [[5,1,1],[5,3,1],[5,4,3],[7,3,3],[11,3,1],[13,2,3],[17,2,5],[19,2,4],[29,2,5],[5,3,5],[5,4,5],[5,3,25],[7,3,7],[11,2,11]]){
 const L=p**W,out=[0n,0n,0n], tails=[0n,0n,0n],mixed=[0n,0n,0n];for(let a=0;a<L;a++)for(let c=0;c<L;c++){
  const d=[a,c,-a-c],ell=[];let n=0;
  for(let i=0;i<3;i++){const u=2*b+d[i],v=d[(i+2)%3]-d[(i+1)%3];const h=vp(u,p,W)-2*vp(v,p,W);ell.push(h);if(h>0)n++;}
  assert(n<=2);out[n]++;checked++;for(let k=1;k<=3;k++){if(ell[0]>=k)tails[k-1]++;if(ell[0]>=k&&ell[1]>=1)mixed[k-1]++;}
 }
 assert.deepEqual(out,readPred(p,W,b));
 const P=BigInt(p),m=vp(b,p,W);
 for(let k=1;k<=3;k++){let z=0n;for(let s=0;2*s+k<=W;s++)z+=(P-1n)*P**BigInt(2*W-3*s-k-1);assert.equal(tails[k-1],z);assert.equal(mixed[k-1],2*m+k<=W?P**BigInt(2*W-4*m-k-1):0n);}
 console.log(JSON.stringify({p,W,b,counts:out.map(String)}));
}
console.log(JSON.stringify({checked}));

function gcd(a,b){return b?gcd(b,a%b):a<0n?-a:a;}
const primes=[5n,7n,11n],P=385n;
function batched(N,D,h){
 const B=P**BigInt(h), n=gcd(N,B), d=gcd(D,B), g=gcd(n,d);
 return {confirmed:gcd(P,d/g),unresolved:g/gcd(g,B/P),lower:d/g,denSat:d/gcd(d,B/P)};
}
let batchCount=0;
for(let h=1;h<=3;h++){
 const k=h+2;
 for(let i=0;i<k**6;i++){
  let x=i, a=[];for(let j=0;j<6;j++){a.push(x%k);x=Math.floor(x/k);}
  const N=primes.reduce((v,p,j)=>v*p**BigInt(a[j]),2n),D=primes.reduce((v,p,j)=>v*p**BigInt(a[j+3]),3n);
  const R=batched(N%(P**BigInt(h)),D%(P**BigInt(h)),h);
  for(let j=0;j<3;j++){
   const p=primes[j],n=a[j],d=a[j+3],un=n>=h&&d>=h;
   assert((R.unresolved%p===0n)===un);
   assert((R.confirmed%p===0n)===(d>n&&n<h));
   assert(vp(Number(R.lower),Number(p),h+1)===Math.max(0,Math.min(d,h)-Math.min(n,h)));
   if(!un&&R.denSat%p!==0n)assert(vp(Number(R.lower),Number(p),h+1)===Math.max(0,d-n));
  }batchCount++;
 }
}
console.log(JSON.stringify({batchedPrimeValuationVectors:batchCount}));
