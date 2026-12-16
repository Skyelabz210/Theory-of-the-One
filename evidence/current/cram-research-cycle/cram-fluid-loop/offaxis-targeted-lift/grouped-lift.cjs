"use strict";
const assert=require('node:assert/strict');
const N=8n, D=4096n*64n*64n*72n;
const powBound=(4n*D)**4n;
const maxNorm=(4n*D)**2n;
let normPeriod=1n,normDigits=0;while(normPeriod<=maxNorm){normPeriod*=11n;normDigits++;}
let finalCount;
function widths(){
 const Ubound=64n*2n*(24n*D*4n*D)**2n*powBound**BigInt(finalCount-1);
 const Tbound=powBound**BigInt(finalCount);
 let P=1n,width=0;while(P<=2n*Ubound||P<=Tbound){P*=11n;width++;}
 return {P,width,Ubound,Tbound};
}
const cos2=[[2n,0n],[0n,1n],[0n,0n],[0n,-1n],[-2n,0n],[0n,-1n],[0n,0n],[0n,1n]];
const c=(n)=>cos2[((n%8)+8)%8], sin=(n)=>c(n-2);
const stencil=[];
for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++)for(let z=-1;z<=1;z++){
 const r=x*x+y*y+z*z;if(r<3)stencil.push([x,y,r===0?12n:r===1?2n:1n]);
}
const group=[];for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++)group.push([x,y,BigInt((x===0?4:1)*(y===0?4:1))]);
const mod=(x,p)=>(x%p+p)%p;
function calc(M,st,shared){
 const read=x=>M?mod(x,M):x;
 const Z=()=>[0n,0n], sc=(a,s)=>a.map(x=>read(x*s)), add=(a,b)=>a.map((x,i)=>read(x+b[i]));
 const mul=([a,b],[c,d])=>[read(a*c+2n*b*d),read(a*d+b*c)];
 const conj=([a,b])=>[a,read(-b)];
 const sq=a=>mul(a,a), One=[1n,0n];
 const out=Array.from({length:64},()=>[Z(),Z(),Z()]);
 let initialNormPoles=0;
 for(let i=0;i<64;i++){
  const x=i>>3,y=i&7,L=x+2*y,R=2*x+y;
  const rho=add([4096n,0n],sc(add(c(3*x+3*y),sc(c(y-x),9n)),-3n));
  const u=add(sc(sin(L),2n),sin(R)), v=add(sc(sin(L),-1n),sc(sin(R),-2n));
  initialNormPoles+= mod(mul(rho,conj(rho))[0],11n)===0n?1:0;
  const norm=add(sq(u),sq(v));
  for(const [ex,ey,w] of st){
   const e=add(sc(u,BigInt(ex)),sc(v,BigInt(ey)));
   const bracket=add(add([8192n,0n],sc(e,384n)),add(sc(sq(e),9n),sc(norm,-3n)));
   const f=sc(mul(rho,bracket),w);
   const ix=(((x+ex+8)&7)<<3)+((y+ey+8)&7);
   out[ix][0]=add(out[ix][0],f);
   out[ix][1]=add(out[ix][1],sc(f,BigInt(ex)));
   out[ix][2]=add(out[ix][2],sc(f,BigInt(ey)));
  }
 }
 const mass=out.reduce((a,x)=>add(a,x[0]),Z());
 assert.deepEqual(mass,[read(64n*D),0n]);
 for(const q of [1,2])assert.deepEqual(out.reduce((a,x)=>add(a,x[q]),Z()),Z());
 if (!shared){
   const classes=new Map(), classIds=[];
   for(const [rho] of out){
     const norm=mod(mul(rho,conj(rho))[0],normPeriod).toString();
     if(!classes.has(norm))classes.set(norm,classes.size);
     classIds.push(classes.get(norm));
   }
   return {classIds,count:classes.size};
 }
 const {classIds,count}=shared;
 const T=Array(count).fill(null);
 for(let i=0;i<64;i++){
   const q=sq(mul(out[i][0],conj(out[i][0])))[0],j=classIds[i];
   if(T[j]===null)T[j]=q;else assert.equal(T[j],q);
 }
 const pref=[One],suff=Array(count+1);suff[count]=One;
 for(let i=0;i<count;i++)pref.push(sc(pref[i],T[i]));
 for(let i=count-1;i>=0;i--)suff[i]=sc(suff[i+1],T[i]);
 return {out, initialNormPoles, outputNormPoles:out.filter(x=>mod(mul(x[0],conj(x[0]))[0],11n)===0n).length,
 T:pref[count][0], U:[[3,3],[-1,1]].map(([qx,qy])=>out.reduce((a,[rho,u,v],i)=>{
  const q=add(sc(u,BigInt(qx)),sc(v,BigInt(qy))),co=c(qx*(i>>3)+qy*(i&7));
  return add(a,mul(mul(sq(mul(q,conj(rho))),co),mul(pref[classIds[i]],suff[classIds[i]+1])));
 },Z()))};
}
const seen=calc(normPeriod,group);
finalCount=seen.count;
const {P,width,Ubound,Tbound}=widths();
const basis=calc(P,group,seen), check=calc(17n**3n,stencil,seen), exact=calc(null,stencil,seen);
const center=x=>x>P/2n?x-P:x;
const auditU=basis.U.map(q=>q.map(center));
assert.deepEqual(auditU,exact.U);
assert.equal(basis.T,exact.T);
assert.deepEqual(basis.out.map(f=>f.map(v=>v.map(center))),exact.out);
assert.deepEqual(exact.U.map(q=>q.map(x=>mod(x,17n**3n))),check.U);
assert.equal(mod(basis.T,17n**3n),check.T);
assert.notEqual(mod(auditU[0][0]+P,17n**3n),check.U[0][0]);
const bits=x=>(x<0n?-x:x).toString(2).length;
const out={digits:width,normDigits,normClasses:finalCount,periodBits:bits(P),boundBits:[bits(Ubound),bits(Tbound)],denominatorBoundedIntegerBits:bits(basis.T),numeratorCoordinateBits:auditU.map(u=>u.map(bits)),initialNormPoles:basis.initialNormPoles,outputNormPoles:basis.outputNormPoles,
 holdout:{numerators:check.U.map(a=>a.map(String)),clearingFactor:String(check.T)},encoded: auditU.map((u,i)=>({coefficients:u.map(String),clearingFactor:String(basis.T),denominatorMultiplier:String(64*(i===0?18:2))}))};
console.log(JSON.stringify(out));
