const emit=x=>console.log(JSON.stringify(x,null,2));

"use strict";
const mods=[7n,11n,13n,19n,17n], M=19019n;
const mod=(x,p)=>(x%p+p)%p, abs=x=>x<0n?-x:x;
const assert=(x,m)=>{if(!x)throw Error(m)};
function inverse(a,m){for(let z=1n;z<m;z++)if(mod(z*a,m)===1n)return z;throw Error("nonunit inverse")}
const coef=mods.slice(0,4).map(p=>M/p*inverse(M/p,p));
const inv6=mods.map(p=>inverse(6n,p));
const c=[[0,0,0]];
for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++)for(let z=-1;z<=1;z++)if([1,2].includes(x*x+y*y+z*z))c.push([x,y,z]);
const sign=(a,b)=>a.every((x,i)=>x===b[i]);
const slot=v=>c.findIndex(x=>sign(v,x));
const wt=c.map(a=>[3328n,556n,278n][a.reduce((s,x)=>s+x*x,0)]);
function sums(a){return [a.reduce((s,x)=>s+x,0n),...[0,1,2].map(k=>a.reduce((s,x,i)=>s+x*BigInt(c[i][k]),0n))]}
function read(a,B){
 assert(B>=0n&&2n*B<M&&2n*B+1n<=17017n,"unsafe signed or checker window");
 let x=mod(a.slice(0,4).reduce((s,r,i)=>s+r*coef[i],0n),M);
 if(x>M/2n)x-=M;
 assert(abs(x)<=B&&mod(x,17n)===mod(a[4],17n),"range or checker disagreement");
 return x;
}
function population(j,q,P){
 const a=wt.map(v=>v*P);
 for(const sx of [-1,1]){a[slot([sx,0,0])]-=q;a[slot([sx,1,0])]+=q}
 const w=j-2n*q;a[0]-=w;a[slot([0,1,0])]+=w;
 return a;
}
const stream=a=>a.map((_,i)=>c.map(([dx],k)=>a[(i-dx+a.length)%a.length][k]));
function run(initial,P,T){
 const n=initial.length,bound=2n*P+40n;
 assert(initial.every(x=>abs(x)<=2n*P),"outside certified input");
 let f=mods.map(p=>initial.map(j=>population(j,0n,P).map(x=>mod(x,p))));
 let carry=initial.map(()=>0n), heat=initial.slice(), denom=1n;
 let max=[0n,1n],hits=0,zero=null;
 let examples=[];
 for(let t=1;t<=T;t++){
  const mom=f.map(a=>a.map(sums)), picked=initial.map((_,i)=>read(mom.map(a=>a[i][2]),bound));
  const old=carry, rem=picked.map((j,i)=>mod(mod(j,6n)+old[i],6n));
  const g=mods.map((p,k)=>picked.map((_,i)=>{
    const j=mom[k][i][2],q=mod((j+old[i]-rem[i])*inv6[k],p);
    return population(j,q,P).map(x=>mod(x,p));
  }));
  f=g.map(stream);carry=rem;
  const oracle=stream(picked.map((j,i)=>{
   const a=population(j,(j+old[i]-rem[i])/6n,P);
   assert(a.every(x=>x>0n),"positive");
   const h=sums(a);assert(h[0]===10000n*P&&h[1]===0n&&h[2]===j&&h[3]===0n,"collision invariants");
   return a;
  }));
  let next=[];
  for(let i=0;i<n;i++){
   const h=sums(oracle[i]);assert(h[0]===10000n*P&&h[1]===0n&&h[3]===0n,"streaming leakage");next.push(h[2]);
   for(let k=0;k<mods.length;k++)for(let l=0;l<19;l++){assert(f[k][i][l]===mod(oracle[i][l],mods[k]),"lane");hits++}
  }
  assert(next.reduce((s,x)=>s+x,0n)===initial.reduce((s,x)=>s+x,0n),"global shear");
  heat=heat.map((x,i)=>heat[(i+n-1)%n]+4n*x+heat[(i+1)%n]);denom*=6n;
  for(let i=0;i<n;i++){
   const err=abs(next[i]*denom-heat[i]);assert(err<40n*denom,"proved sup bound");
   if(err*max[1]>max[0]*denom)max=[err,denom];
  }
  if(zero===null&&next.every(x=>x===0n))zero=t;
  if(T<10)examples.push([next.map(String),carry.map(String)]);
 }
 return {n,scale:String(P),T,firstZero:zero,hits,maxScaledErrorTimes1000000:String((max[0]*1000000n+max[1]-1n)/max[1]),examples};
}
const j=[0n,1n,2n,1n,0n,-1n,-2n,-1n];
const originals=[1n,36n,144n].map(P=>run(j.map(x=>P*x),P,130));
const refined=[8,16,32].map(n=>{
 const P=144n;
 return run(Array.from({length:n},(_,i)=>{const k=i<=n/4?i:i<=3*n/4?n/2-i:i-n;return BigInt(k)*8n*P/BigInt(n)}),P,n*n/2);
});
const periodic=run([1n,0n,-1n],1n,4);
assert(JSON.stringify(periodic.examples[0])===JSON.stringify(periodic.examples[3]),"period witness");
let caught=0;
const x=-2n,a=mods.map(p=>mod(x,p));
for(let i=0;i<4;i++)for(let k=1n;k<mods[i];k++){
 const r=a.slice();r[i]=mod(r[i]+k,mods[i]);try{read(r,328n)}catch(e){caught++}
}
assert(caught===46,"fault test");
emit({originals,refined,periodic,heldOutFaultsCaught:caught});

