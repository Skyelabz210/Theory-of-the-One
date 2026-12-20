"use strict";
const shifts=(x,k)=>x.map((_,i)=>x[(i-k+x.length)%x.length]);
const add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),mul=(k,a)=>a.map(x=>k*x);
const D=x=>sub(shifts(x,1),shifts(x,-1));
const L=x=>sub(add(shifts(x,1),shifts(x,-1)),mul(2,x));
const A=([d,j])=>[add(d,sub(shifts(j,1),j)),shifts(j,1)];
const G=q=>[L(q),D(q)];
const H=([d,j])=>sub(D(d),L(j));
const B=([d,j])=>add(D(d),L(j));
const step=(x,q)=>A(x).map((v,i)=>add(v,G(q)[i]));
const insist=(b)=>{if(!b)throw Error("check failed")};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function rank(cols,p){const mod=x=>(x%p+p)%p;const a=cols.map(c=>c.map(mod));let r=0;
  for(let j=0;j<a[0].length&&r<a.length;j++){let i=r;while(i<a.length&&!a[i][j])i++;if(i===a.length)continue;
    [a[i],a[r]]=[a[r],a[i]];
    for(i=r+1;i<a.length;i++)if(a[i][j]){const c=a[i][j],d=a[r][j];for(let k=j;k<a[i].length;k++)a[i][k]=mod(d*a[i][k]-c*a[r][k]);}r++;}
  return r;
}
let rankChecks=0,stencilChecks=0;
for(let n=3;n<=40;n++){
 const cols=[[],[],[]];
 for(let i=0;i<n;i++){
  const q=Array.from({length:n},(_,j)=>+(i===j)),g=G(q),ag=A(g),aag=A(ag);
  cols[0].push(g.flat());cols[1].push(ag.flat());cols[2].push(aag.flat());
  const x=[q.map((_,j)=>i-j),q.map((_,j)=>2*j-i)],u=q.map((v,j)=>v+3*j-i);
  insist(eq(H(step(step(x,q),u)),add(B(A(x)),mul(2,D(L(q))))));stencilChecks++;
 }
 for(const p of [2,3,5,7,11,17,19]){
  const r2=rank(cols[0].concat(cols[1]),p),r3=rank(cols.flat(),p);
  insist(r2===r3);
  if(p===2)insist(r2===rank(cols[0],p));else insist(2*n-r2===2+ +(n%2===0)+ +(n%p===0));
  rankChecks++;
 }
}
const gcd=(a,b)=>b?gcd(b,a%b):a<0n?-a:a;
function frac(a,b=1n){const g=gcd(a,b);return b<0n?[-a/g,-b/g]:[a/g,b/g]}
const fa=([a,b],[c,d])=>frac(a*d+b*c,b*d),fs=([a,b],[c,d])=>frac(a*d-b*c,b*d),
 fm=([a,b],[c,d])=>frac(a*c,b*d),fd=([a,b],[c,d])=>frac(a*d,b*c);
const sc=(a,k)=>fm(a,frac(BigInt(k)));
const vadd=(a,b)=>a.map((v,i)=>fa(v,b[i]));
const vsub=(a,b)=>a.map((v,i)=>fs(v,b[i]));
const rd=x=>vsub(shifts(x,1),shifts(x,-1)),rl=x=>vsub(vadd(shifts(x,1),shifts(x,-1)),x.map(v=>sc(v,2)));
const rh=([d,j])=>vsub(rd(d),rl(j));
function phys([d,j],b){
 const rho=d.map(v=>fa(v,b)),v=rho.map((r,i)=>fd(fm(j[i],j[i]),sc(r,2))), q=d.map((r,i)=>fa(fs(fd(r,frac(6n)),fd(j[i],frac(2n))),v[i]));
 for(let i=0;i<d.length;i++){
 const a=fd(rho[i],frac(6n));insist([fa(fa(a,fd(j[i],frac(2n))),v[i]),fa(fs(a,fd(j[i],frac(2n))),v[i]),fs(sc(a,4),sc(v[i],2))].every(x=>x[0]>0n));}
 return [vadd(vadd(d,vsub(shifts(j,1),j)),rl(q)),vadd(shifts(j,1),rd(q))];
}
const b=frac(10000n), x=[[3n,-3n,0n],[1n,1n,-2n]].map(row=>row.map(v=>frac(v))), y=phys(x,b);
insist(rh(y).every(a=>a[0]===0n));
const [num,den]=rh(phys(y,b))[0];insist(num===-22491n&&den===24992500n);
const show=(f,k)=>{let [a,b]=f;a*=BigInt(k);const g=gcd(a,b);a/=g;b/=g;for(let i=0n;i<121n;i++)if((i*b-a)%121n===0n)return Number(i);throw Error("nonunit");};
const seed=[1n,3n,4n].map(x=>frac(x)),eps=frac(121n,1332n),z=[frac(0n),frac(0n),frac(0n)];
const p0=phys([seed,z],frac(0n)),p1=phys([[fa(seed[0],eps),fs(seed[1],eps),seed[2]],z],frac(0n));
const reads=(x,k)=>x[0].map((v,i)=>[show(v,k),show(x[1][i],k)]);
const p2=reads(phys(p0,frac(0n)),11),p3=reads(phys(p1,frac(0n)),11);
insist(eq(reads(p0,1),[[22,101],[23,60],[84,81]])&&eq(reads(p0,1),reads(p1,1)));
insist(eq(p2,[[64,22],[45,12],[100,87]])&&eq(p3,[[9,22],[12,100],[67,120]]));
console.log(JSON.stringify({rankChecks,stencilChecks,positiveNonlinearTwoStep:[String(num),String(den)],poleAlias:[p2,p3]}));
