'use strict';
const assert=require('node:assert/strict');
const ps=[5n,7n,11n,13n,17n,19n,29n],P=ps.reduce((x,y)=>x*y), h=2;
const mod=(x,m)=>(x%m+m)%m, bits=m=>(m-1n).toString(2).length;
const clipped=(a,p,h)=>{let v=0;for(;v<h&&a%p===0n;v++)a/=p;return v;};
const gcd=(a,b)=>{for(;b;)[a,b]=[b,a%b];return a;};
const U0=2n*11n**3n*29n**4n*2n**100n,b=U0/2n+1n,V0=2n*11n*29n**2n;
const source=(id,U,V=V0)=>{const d0=U-2n*b,d1=(V-d0)/2n,d2=-d0-d1;assert.equal(d1-d2,V);assert([d0,d1,d2].every(d=>b+d>0n));return {id,d:[d0,d1,d2]};};
const real=source('launch-real',U0);
const spoof=source('launch-p11-alias',U0+2n*P**2n*29n**3n);
let k=1n; while((U0+2n*P**2n*11n**2n*29n**2n*k)%29n**5n!==0n)k++;
const deep29=source('launch-p29-deeper',U0+2n*P**2n*11n**2n*29n**2n*k);
k=1n;while((U0+2n*P**5n*k)%31n!==0n)k++;
const exterior=source('launch-p31',U0+2n*P**5n*k);
assert(U0%31n!==0n);
const phase='launch-before-step-1';
function get(src,i,M){return {id:src.id,phase,i,M,r:mod(src.d[i],M)};}
const bind=(x,id,i,M)=>{assert.deepEqual([x.id,x.phase,x.i,x.M],[id,phase,i,M]);return x.r;};
const project=(x,p,t)=>mod(x,p**BigInt(t));
const readset=(src,kind,id=src.id,inject=null)=>{
 const cost=[], take=(i,M)=>{
  const pkt=inject?.(i,M)??get(src,i,M), R=bind(pkt,id,i,M);
  cost.push({coordinate:i,modulus:String(M),bits:bits(M)});return R;
 };
 const m=P**BigInt(h), X=take(0,m),Y=take(1,m);
 const N=mod((X+2n*Y)**2n,m),D=mod(2n*b+X,m);
 const n=gcd(N,m),d=gcd(D,m),g=gcd(n,d),C=d/g,T=g/gcd(g,P);
 const out={}, unknown=ps.filter(p=>T%p===0n);
 assert.deepEqual(unknown,[11n,29n]);
 for(const p of ps)if(T%p!==0n)out[p]=C%p===0n;
 let X11,X29,Y29,t29;
 if(kind==='adaptive'){
  X11=take(0,11n**3n);
  X29=take(0,29n**3n);Y29=take(1,29n**3n);
  const s=clipped(X29+2n*Y29,29n,3);assert(s<3);
  t29=2*s+1;const mid=X29;X29=take(0,29n**BigInt(t29));assert.equal(project(X29,29n,3),mid);
 }else if(kind==='predeclared-mixed'){
  const M=11n**3n*29n**5n, X=take(0,M);
  X11=project(X,11n,3);X29=project(X,29n,5);Y29=take(1,29n**3n);t29=5;
 }else {
  const M=(kind==='single-common'?11n*29n:P)**5n,X=take(0,M),Y=take(1,M);
  X11=project(X,11n,3);X29=project(X,29n,5);Y29=project(Y,29n,3);t29=5;
 }
 // All fine reads must agree with their corresponding authentic coarse residue on the overlap.
 assert.equal(project(X11,11n,2),project(X,11n,2));
 assert.equal(project(X29,29n,2),project(X,29n,2));
 assert.equal(project(Y29,29n,2),project(Y,29n,2));
 const v11=clipped(X+2n*Y,11n,2),v29=clipped(X29+2n*Y29,29n,3);
 assert.equal(v11,1);assert.equal(t29,2*v29+1);
 out[11]=project(2n*b+X11,11n,2*v11+1)===0n;
 out[29]=project(2n*b+X29,29n,t29)===0n;
 return {out,cost,totalBits:cost.reduce((s,x)=>s+x.bits,0),refiningBits:cost.slice(2).reduce((s,x)=>s+x.bits,0),reads:cost.length};
};
const reference=src=>{
 const [a,c,d]=src.d.map(x=>x+b);
 const density6=4n*a+c+d,momentum6=c-d;
 assert.equal(density6,3n*(2n*b+src.d[0]));
 const numerator=momentum6**2n, denominator=12n*density6;
 return Object.fromEntries([...ps,31n].map(p=>[p,clipped(denominator,p,200)>clipped(numerator,p,200)]));
};
const want=reference(real);
const same=(x,y)=>ps.every(p=>x[p]===y[p]);
const results=Object.fromEntries(['adaptive','predeclared-mixed','single-common','blanket'].map(k=>{
 const r=readset(real,k);assert(same(r.out,want));return [k,r];
}));
for(const x of [spoof,deep29,exterior])for(const i of [0,1])assert.equal(get(x,i,P**2n).r,get(real,i,P**2n).r);
assert.equal(want[11],true);assert.equal(want[29],false);
assert.equal(reference(spoof)[11],false);assert.equal(reference(deep29)[29],true);
for(const x of [spoof,deep29])assert(same(readset(x,'adaptive').out,reference(x)));
assert.throws(()=>readset(real,'adaptive',real.id,(i,M)=>M===11n**3n?get(spoof,i,M):null));
const forged=readset(real,'adaptive',real.id,(i,M)=>M===11n**3n?{...get(spoof,i,M),id:real.id}:null);
assert.equal(forged.out[11],false);
for(const i of [0,1])assert.equal(get(exterior,i,P**5n).r,get(real,i,P**5n).r);
assert.equal(want[31],false);assert.equal(reference(exterior)[31],true);
console.log(JSON.stringify({family:ps.map(String),P:String(P),observable:'first grouped collision plane-0 J^2/(2 rho)',pressureDenominatorPrimePresence:want,results,negative:{p11SaturatedAlias:reference(spoof)[11],p29CancellationAlias:reference(deep29)[29],wrongSourceRejected:true,forgedCoarseCompatibleResult:forged.out[11],outside31Alias:reference(exterior)[31]}},null,2));
