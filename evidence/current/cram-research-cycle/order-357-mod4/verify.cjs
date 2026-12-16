"use strict";
// All stored entries are residues mod 4. Degrees are bounded integer indices.
const N=1800;
const zero=()=>new Uint8Array(N+1);
const one=()=>{const a=zero();a[0]=1;return a};
const put=(a,b,k,c=1)=>{for(let i=0;i+k<=N;i++)a[i+k]=(a[i+k]+c*b[i])&3};
function strip(a,k,sign){for(let j=k;j<=N;j++)a[j]=(a[j]+sign*a[j-k])&3}
function source(start,step,shift,ds,sign){const out=zero();for(let n=start;shift(n)<=N;n+=step){const a=one();for(const d of ds(n))strip(a,d,sign);put(out,a,shift(n))}return out}
const seq=(a,n,d=1)=>Array.from({length:n},(_,i)=>a+i*d);
const third=source(0,1,n=>n*n,n=>seq(1,n).flatMap(i=>[i,i]),-1);
const fifth=[source(0,1,n=>n*n,n=>seq(1,n),-1),source(0,1,n=>n*(n+1),n=>seq(1,n),-1)];
const seven=[source(0,1,n=>n*n,n=>seq(n+1,n),1),source(1,1,n=>n*n-1,n=>seq(n,n),1),source(0,1,n=>n*(n+1),n=>seq(n+1,n+1),1)];
const g=(a,b)=>source(0,1,n=>b*n*(n+1),n=>seq(a,n+1,b).concat(seq(b-a,n+1,b)),1);
function mul(a,b,k=1){const c=zero();for(let j=0;k*j<=N;j++)if(b[j])put(c,a,k*j,b[j]);return c}
function ladder(a,k){let r=one();for(let j=1;j<=N;j*=k)r=mul(r,a,j);return r}
const p=one();for(let i=1;i<=N;i++)strip(p,i,1);
const first=(a,b)=>{let i=a.findIndex((x,i)=>x!==b[i]);return i<0?null:[i,a[i],b[i]]};
const raw5=ladder(mul(...fifth),5),raw7=ladder(seven.reduce((a,b)=>mul(a,b)),28);
put(fifth[0],g(2,10),2,2);put(fifth[1],g(4,10),3,2);
const alt=zero();alt[0]=2;put(alt,seven[0],0,-1);put(alt,g(1,7),1,2);
seven[0]=alt;put(seven[1],g(2,7),1,-2);put(seven[2],g(3,7),2,-2);
const repaired7=seven.reduce((a,b)=>mul(a,b));
const sq=one();for(let j=1;14*j*j<=N;j++)sq[14*j*j]=2;
const results={degrees:N+1,raw5:first(raw5,third),raw7:first(raw7,third),noSquare:first(ladder(repaired7,28),third),fifth:first(ladder(mul(...fifth),5),third),seventh:first(ladder(mul(repaired7,sq),28),third),partition:first(p,third)};

const expected={degrees:1801,raw5:[2,0,2],raw7:[1,3,1],noSquare:[14,1,3],fifth:null,seventh:null,partition:null};
if(JSON.stringify(results)!==JSON.stringify(expected))throw Error(JSON.stringify(results));
console.log(JSON.stringify(results));
