"use strict";
const fs=require("node:fs"), check=(b,s)=>{if(!b)throw Error(s);};
const patch=(s,a,b)=>{check(s.split(a).length===2,"source drift: "+a);return s.replace(a,b);};
let source=fs.readFileSync(process.argv[2],"utf8");
source=patch(source,"const i=pw(z,n/4n)","z=pw(z,BigInt(process.env.CRAM_GALOIS_POWER??1));\n const i=pw(z,n/4n)");
source=patch(source,"end=N2/32","end=N2/64");
source=patch(source,"if(k!==0&&k<begin)continue;","/* retain every time */");
source=patch(source,"return {N,modulus:String(M),comparisons,","return {alpha:String(2n*z[1][0]%M),N,modulus:String(M),comparisons,");
const all={};
for(const ring of ["first","second"]){
 const a=[], rows=[]; let p,m;
 for(const k of [1,3,5,7])new Function("process","console",source)({env:{CRAM_MOD_ONLY:"1",CRAM_GALOIS_POWER:k,CRAM_SPLIT_PRIME:ring},argv:["node","quartic","16"]},{log:x=>{
  const r=JSON.parse(x)[0]; check(r.N===16,"source mesh");
  m=BigInt(r.modulus);
  p=ring==="first"?998244353n:2013265921n;
  a.push(BigInt(r.alpha));
  rows.push(r.out.map(t=>[BigInt(t.lane[0]),BigInt(t.lane[3])]));
 }});
 const mod=x=>(x%m+m)%m;
 const det=mod(a.reduce((x,u,i)=>a.slice(i+1).reduce((r,v)=>r*(v-u),x),1n));
 check(mod(det*det)===2048n,"Vandermonde determinant squared");
 const inv=x=>{
  let u=mod(x),v=m,c=1n,d=0n;
  while(v){const q=u/v;[u,v]=[v,u-q*v];[c,d]=[d,c-q*d];}
  check(u===1n,"inverse");return mod(c);
 };
 const interpolate=y=>{
  const mat=a.map((x,i)=>[1n,x,mod(x*x),mod(x*x*x),y[i]]);
  for(let i=0;i<4;i++){
   const j=mat.findIndex((r,j)=>j>=i&&r[i]%p!==0n);
   check(j>=i,"no unit pivot");
   [mat[i],mat[j]]=[mat[j],mat[i]];
   const v=inv(mat[i][i]);mat[i]=mat[i].map(q=>mod(q*v));
   for(let k=0;k<4;k++)if(k!==i){const f=mat[k][i];mat[k]=mat[k].map((q,l)=>mod(q-f*mat[i][l]));}
  }
  const h=mat.map(x=>x[4]);
  check(a.every((x,i)=>mod(h.reduceRight((acc,v)=>acc*x+v,0n))===y[i]),"interpolation re-evaluation");
  return h;
 };
 const coef=Array.from({length:5},(_,t)=>[0,1].map(j=>interpolate(rows.map(r=>r[t][j]))));
 check(coef[0].every(c=>c.slice(1).every(x=>x===0n)),"rational launch");
 check(coef.slice(1).every(rs=>rs.every(r=>r[1]!==0n||r[3]!==0n)),"quadratic omission is visible");
 all[ring]={alphas:a,det,coefs:coef};
}
console.log(JSON.stringify(all,(_,x)=>typeof x==="bigint"?String(x):x));
