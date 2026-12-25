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

 const tr=(i,g)=>{let [x,y]=qxy(i);if(g&2)[x,y]=[y+8,x+8];if(g&1)[x,y]=[-x,-y];return addr(x,y);};
 const reps=[], where=grid.map(()=>null);
 for(const i of grid)if(!where[i]){
   const j=reps.length, members=new Set();
   for(let g=0;g<4;g++){const k=tr(i,g);members.add(k);if(!where[k])where[k]=[j,g];}
   reps.push({i,n:members.size,b:tr(i,1)===i?0:tr(i,2)===i?1:tr(i,3)===i?-1:2});
 }
 const pack=([r,u,v],b)=>{
  check(b===2||(b===0?eq(u,Z)&&eq(v,Z):eq(v,sc(u,BigInt(b)))),"stabilizer");
  return b===2?[r,u,v]:b===0?[r]:[r,u];
 };
 const get=(st,j,g)=>{
  const [r,u=Z,v=Z]=st[j],b=reps[j].b, uv=b===2?[u,v]:[u,sc(u,BigInt(b))];
  if(g&2)uv.reverse();
  if(g&1)return [r,sc(uv[0],-1n),sc(uv[1],-1n)];
  return [r,...uv];
 };
 function packedStep(st,launch){
  return reps.map(({i,b})=>{
   const [x,y]=qxy(i), field=[Z,Z,Z];
   for(const [a,bp,w] of group){
    const [j,g]=where[addr(x-a,y-bp)],[rho,u,v]=get(st,j,g);
    const z=add(sc(u,BigInt(a)),sc(v,BigInt(bp))), E=add(sc(sq(z),9n),sc(add(sq(u),sq(v)),-3n));
    const f=sc(launch?mul(rho,add(add(C(2n),sc(z,6n)),E)):add(sc(add(rho,sc(z,3n)),2n),mul(E,inv(rho))),w*i72);
    for(const [k,s] of [1n,BigInt(a),BigInt(bp)].entries())field[k]=add(field[k],sc(f,s));
   }
   return pack(field,b);
  });
 }
 let packed=reps.map(({i,b})=>pack(source[i],b)), packedChecks=0;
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
  packed=packedStep(packed,t===0);
  for(const [i,[j,g]] of where.entries())for(const [m,f] of get(packed,j,g).entries()){
   check(eq(f,ref[i][m]),"packed state with independent full populations");packedChecks++;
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
 const compressed=[[3,3],[-1,1]].map(([qx,qy])=>{
  const a=reps.reduce((agg,{i,n},j)=>{
   const [rho,u,v]=get(packed,j,0),[x,y]=qxy(i),q=add(sc(u,BigInt(qx)),sc(v,BigInt(qy)));
   return add(agg,sc(mul(sq(mul(q,inv(rho))),cos(qx*x+qy*y)),BigInt(n)));
  },Z);
  return sc(a,-8n*inv(C(BigInt(256*(qx*qx+qy*qy))))[0]);
 });
 const pressure=[[3,3],[-1,1]].map(([x,y])=>{
  const a=readPressure(state,x,y,false), b=readPressure(ref,x,y,true);
  check(eq(a,b),"pressure cross expansion mismatch");check(eq(a,compressed[x===3?0:1]),"packed pressure");check(unit(a),"expected unit pressure target");
  return a.map(String);
 });

 const modes=[[3,3],[-1,1]];
 const choose=reps.findIndex(({i,b})=>{
   if(b!==2)return false;
   const [x,y]=qxy(i),[r,u,v]=state[i];
   return modes.every(([a,b])=>unit(cos(a*x+b*y))&&unit(add(sc(u,BigInt(a)),sc(v,BigInt(b))))&&unit(add(sc(u,BigInt(b)),sc(v,-BigInt(a)))));
 });
 check(choose>=0,"no generic orbit derivative control");
 const i=reps[choose].i, old=state[i], cap=11n**20n;
 const disk=cap*193n**3n*998244353n**3n*2013265921n**3n;
 const slopes=[0n,1n,2n,99n].map(k=>{
   const param=mul(C(read(disk)),inv(C(read(1n+k*disk))));
   const d=inv(add(One,sq(param)));
   const co=mul(add(One,sc(sq(param),-1n)),d), sn=sc(mul(param,d),2n);
   check(eq(add(sq(co),sq(sn)),One),"orthogonality");
   const w=[old[0],add(mul(co,old[1]),sc(mul(sn,old[2]),-1n)),add(mul(sn,old[1]),mul(co,old[2]))];
   check(eq(add(sq(old[1]),sq(old[2])),add(sq(w[1]),sq(w[2]))),"point kinetic energy numerator");
   const packedPerturb=packed.slice();packedPerturb[choose]=w;
   const next=where.map(([j,g])=>get(packedPerturb,j,g));
   const identical=next.every((z,i)=>z.every((f,j)=>f.every((t,k)=>mod(t-state[i][j][k],cap)===0n)));
   check(identical,"same capped state");
   check([1,2].every(a=>eq(next.reduce((s,z)=>add(s,z[a]),Z),Z)),"total momentum");
   const differences=modes.map(([x,y])=>add(readPressure(next,x,y,true),sc(readPressure(state,x,y,false),-1n)));
   check(differences.every(f=>f.every(t=>t%cap===0n)&&f.some(t=>t!==0n)),"separated first extra digit");
   return {k:String(k),digitDifferences:differences.map(z=>z.map(x=>String(x/cap)))};
 });
 return {width:w,rep:i,orbit:[0,1,2,3].map(g=>tr(i,g)),periodDigits:20,slopes,heldOutPeriods:['193^3','998244353^3','2013265921^3']};
}
console.log(JSON.stringify(run(21)));
