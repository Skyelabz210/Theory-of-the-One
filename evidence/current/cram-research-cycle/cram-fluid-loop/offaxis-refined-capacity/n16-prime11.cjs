"use strict";
const N=16,p=11n, grid=Array.from({length:256},(_,i)=>i);
const P=w=>p**BigInt(w), mod=(x,q)=>(x%q+q)%q, qxy=i=>[i>>4,i&15], addr=(x,y)=>((x&15)<<4)+(y&15);
const check=(ok,msg)=>{if(!ok)throw Error(msg);};
const full=[],group=[], Z=[0n,0n,0n,0n], C=x=>[x,0n,0n,0n], One=C(1n);
const eq=(a,b)=>a.every((x,i)=>x===b[i]);
for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++){
 group.push([x,y,BigInt((x===0?4:1)*(y===0?4:1))]);
 for(let z=-1;z<=1;z++){
   const d=x*x+y*y+z*z;
   if(d<3)full.push([x,y,d===0?12n:d===1?2n:1n]);
 }
}
function root(w){
 let a=3n,M=p;
 for(let i=1;i<w;i++){let q=M*p;while(mod(a*a+2n,q)!==0n)a+=M;M=q;}
 return a;
}
function arithmetic(w,a){
 const M=P(w),read=x=>mod(x,M);
 const add=(a,b)=>a.map((x,i)=>read(x+b[i])), sc=(a,t)=>a.map(x=>read(x*t));
 const unit=a=>a.some(x=>x%p!==0n);
 function mulMod(u,v,q){
  const y=Array(7).fill(0n);
  for(let j=0;j<4;j++)for(let k=0;k<4;k++)y[j+k]+=u[j]*v[k];
  for(let j=6;j>=4;j--){const x=mod(y[j],q);y[j-4]+=x;y[j-2]-=a*x;}
  return y.slice(0,4).map(x=>mod(x,q));
 }
 const mul=(u,v)=>mulMod(u,v,M), sq=u=>mul(u,u);
 function pow(u,k,q=M){
  let r=One;for(;k;k>>=1n,u=mulMod(u,u,q))if(k&1n)r=mulMod(r,u,q);return r;
 }
 // Inverse on the base lane mod 11: extended Euclid on the element and the ring's relation.
 function euclid(u,relation){
  const at=x=>mod(x,p);
  const unit=x=>{let a=x,b=p,s=1n,t=0n;while(b){const q=a/b;[a,b,s,t]=[b,a-q*b,t,s-q*t];}return at(s);};
  const trim=v=>{while(v.length&&!v[v.length-1])v.pop();return v;};
  let r=relation.map(at),s=trim(u.map(at)),t=[],v=[1n];
  while(s.length>1){
   const k=unit(s[s.length-1]),a=r.slice(),c=Array.from({length:relation.length},(_,i)=>t[i]??0n);
   while(a.length>=s.length){
    const h=a.length-s.length,q=at(a[a.length-1]*k);
    s.forEach((x,i)=>{a[i+h]=at(a[i+h]-q*x);});
    v.forEach((x,i)=>{if(x)c[i+h]=at(c[i+h]-q*x);});
    trim(a);
   }
   [r,s,t,v]=[s,a,v,c];
  }
  if(!s.length)throw Error('nonunit');
  const k=unit(s[0]);
  return u.map((_,i)=>at((v[i]??0n)*k));
 }
 const relation=[-1n,0n,a,0n,1n]; // z^4 + a z^2 - 1
 function inv(u){
  check(unit(u),"nonunit refusal");
  let x=euclid(u,relation);
  for(let k=1;k<w;k*=2)x=mul(x,add(C(2n),sc(mul(u,x),-1n)));
  check(eq(mul(u,x),One),"invalid reciprocal");
  return x;
 }
 const z=[0n,1n,0n,0n],zp=Array.from({length:16},(_,i)=>pow(z,BigInt(i)));
 check(eq(zp[8],C(M-1n)),"root order");
 const i2=inv(C(2n))[0];
 const cos=t=>sc(add(zp[t&15],zp[-t&15]),i2);
 const sin=t=>sc(mul(add(zp[t&15],sc(zp[-t&15],-1n)),zp[4]),-i2);
 return {M,read,add,sc,mul,sq,unit,inv,cos,sin};
}
function run(w){
 const a=root(w);
 const {M,read,add,sc,mul,sq,unit,inv,cos,sin}=arithmetic(w,a);
 const i64=inv(C(64n))[0], i8192=inv(C(8192n))[0], i72=inv(C(72n))[0];
 const source=grid.map(i=>{
  const [x,y]=qxy(i), s=sin(x+2*y),t=sin(2*x+y);
  const rho=add(One,sc(add(cos(3*x+3*y),sc(cos(y-x),9n)),-3n*i8192));
  return [rho,sc(add(sc(s,2n),t),i64),sc(add(s,sc(t,2n)),-i64)];
 });
 const mk=()=>grid.map(()=>[Z,Z,Z]);
 function first(xs,dirs){
  const ys=mk();
  for(const [i,[rho,u,v]] of xs.entries()){
   const [x,y]=qxy(i),norm=add(sq(u),sq(v));
   for(const [a,b,w] of dirs){
    const z=add(sc(u,BigInt(a)),sc(v,BigInt(b)));
    const f=sc(mul(rho,add(add(C(2n),sc(z,6n)),add(sc(sq(z),9n),sc(norm,-3n)))),w*i72);
    const k=addr(x+a,y+b);
    for(const [j,t] of [1n,BigInt(a),BigInt(b)].entries())ys[k][j]=add(ys[k][j],sc(f,t));
   }
  }
  return ys;
 }
 function step(xs,dirs){
  const ys=mk();
  for(const [i,[rho,j,k]] of xs.entries()){
   const [x,y]=qxy(i),norm=add(sq(j),sq(k)),rInv=inv(rho);
   for(const [a,b,w] of dirs){
    const z=add(sc(j,BigInt(a)),sc(k,BigInt(b)));
    const f=sc(add(sc(add(rho,sc(z,3n)),2n),mul(add(sc(sq(z),9n),sc(norm,-3n)),rInv)),w*i72);
    const jj=addr(x+a,y+b);
    for(const [k,t] of [1n,BigInt(a),BigInt(b)].entries())ys[jj][k]=add(ys[jj][k],sc(f,t));
   }
  }
  return ys;
 }
 const initials=grid.filter(i=>!unit(source[i][0])), poles=[initials];
 let state,ref,comparisons=0;
 for(let t=0;t<4;t++){
  state=t===0?first(source,group):step(state,group);
  ref=t===0?first(source,full):step(ref,full);
  for(let k=0;k<3;k++){
   const s=state.reduce((a,z)=>add(a,z[k]),Z);
   check(eq(s,C(k===0?read(256n):0n)),"mass or momentum conservation");
   for(let i=0;i<256;i++){check(eq(state[i][k],ref[i][k]),"full population mismatch");comparisons++;}
  }
  poles.push(grid.filter(i=>!unit(state[i][0])));
 }
 function readPressure(xs,qx,qy,expand){
  const z=xs.reduce((acc,[rho,j,k],i)=>{
   const [x,y]=qxy(i), invR=inv(rho), u=sc(mul(j,invR),BigInt(qx)), v=sc(mul(k,invR),BigInt(qy));
   const H=expand?add(add(sq(u),sq(v)),sc(mul(u,v),2n)):sq(add(u,v));
   return add(acc,mul(H,cos(qx*x+qy*y)));
  },Z);
  return sc(z,-8n*inv(C(BigInt(256*(qx*qx+qy*qy))))[0]);
 }
 const pressure=[[3,3],[-1,1]].map(([x,y])=>{
  const a=readPressure(state,x,y,false), b=readPressure(ref,x,y,true);
  check(eq(a,b),"pressure cross expansion mismatch");check(unit(a),"expected unit pressure target");
  return a.map(String);
 });
 return {width:w,root:String(a),nonunitIndices:poles,comparisons,scaleBump:[0,0,0,0],widthLoss:[0,0,0,0],pressure};
}
const runs=[run(1),run(12),run(20)];
for(const r of runs.slice(0,-1))for(let j=0;j<2;j++)check(r.pressure[j].every((x,i)=>BigInt(x)===mod(BigInt(runs[2].pressure[j][i]),P(r.width))),"nested precision mismatch");
check(runs.every(r=>r.nonunitIndices.slice(1).every(x=>x.length===0)),"unexpected post-launch poles");
console.log(JSON.stringify(runs,null,2));
