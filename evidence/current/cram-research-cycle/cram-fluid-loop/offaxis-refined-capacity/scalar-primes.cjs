"use strict";
const N=16n,grid=Array.from({length:256},(_,i)=>i), modes=[[3,3],[-1,1]], check=(x,m)=>{if(!x)throw Error(m);};
const full=[];
for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++)for(let z=-1;z<=1;z++){
 const d=x*x+y*y+z*z;if(d<3)full.push([x,y,d===0?12n:d===1?2n:1n]);
}
function lane(p,g){
 const m=p**3n, mod=(x,q=m)=>(x%q+q)%q;
 const pw=(x,n,q=m)=>{let a=1n;for(;n;n>>=1n,x=mod(x*x,q))if(n&1n)a=mod(a*x,q);return a;};
 const inv=x=>{check(mod(x,p)!==0n,"nonunit inversion");let a=mod(x),b=m,s=1n,t=0n;while(b){const q=a/b;[a,b,s,t]=[b,a-q*b,t,s-q*t];}const y=mod(s);check(mod(y*x)===1n,"inverse");return y;}; // extended Euclid
 let z=pw(g,(p-1n)/16n,p);
 for(let P=p;P<m;P*=p)while(pw(z,16n,P*p)!==1n)z+=P;
 check(pw(z,8n)===m-1n,"root");
 const i=pw(z,4n), i2=inv(2n), sine2=inv(2n*i);
 const c=t=>mod((pw(z,BigInt(t&15))+pw(z,BigInt(-t&15)))*i2);
 const s=t=>mod((pw(z,BigInt(t&15))-pw(z,BigInt(-t&15)))*sine2);
 function launch(i){
  const x=i>>4,y=i&15;
  const r=mod(1n-3n*inv(8192n)*(c(3*x+3*y)+9n*c(y-x)));
  const u=mod((2n*s(x+2*y)+s(2*x+y))*inv(64n));
  const v=mod(-(s(x+2*y)+2n*s(2*x+y))*inv(64n));
  return [r,u,v];
 }
 let cur=grid.map(launch);
 const poles=[], i72=inv(72n);
 for(let k=0;k<=4;k++){
  const holes=grid.filter(i=>cur[i][0]%p===0n);poles.push(holes);
  if(k===4)break;
  if(k>0&&holes.length)return {prime:String(p),poles,refusedInput:k};
  const next=grid.map(()=>[0n,0n,0n]);
  for(const [i,[r,U,V]] of cur.entries()){
   const x=i>>4,y=i&15;
   for(const [a,b,w] of full){
     const t=BigInt(a)*U+BigInt(b)*V;
     const h=9n*t*t-3n*(U*U+V*V);
     const f=mod(w*i72*(k===0?r*(2n+6n*t+h):2n*(r+3n*t)+h*inv(r)));
     const out=next[(((x+a)&15)<<4)+((y+b)&15)];
     out[0]+=f;out[1]+=f*BigInt(a);out[2]+=f*BigInt(b);
   }
  }
  cur=next.map(row=>row.map(x=>mod(x)));
  check([0,1,2].every(j=>mod(cur.reduce((a,x)=>a+x[j],0n))===(j===0?256n%m:0n)),"conservation");
 }
 if(poles[4].length)return {prime:String(p),poles,refusedPressure:true};
 function read(state){return modes.map(([qx,qy])=>{
  const sum=state.reduce((a,[r,U,V],i)=>{
   const x=i>>4,y=i&15, invR=inv(r), j=mod(2n*U*invR),k=mod(2n*V*invR);
   const va=BigInt(qx)*j,vb=BigInt(qy)*k, ph=mod(c(qx*x)*c(qy*y)-s(qx*x)*s(qy*y));
   return a+ph*(va*va+2n*va*vb+vb*vb);
  },0n);
  return mod(-2n*sum*inv(N*N*BigInt(qx*qx+qy*qy)));
 });}
 const pressure=read(cur), bad=pressure.map(x=>mod(-x)), corrupt=cur.map(x=>x.slice());
 corrupt[0][1]=mod(corrupt[0][1]+11n**20n);
 const hidden=read(corrupt);
 check(pressure.every((x,i)=>x!==bad[i]&&x!==hidden[i]),"fault not detected");
 return {prime:String(p),modulus:String(m),root:String(z),poles,pressure:pressure.map(String),flip:bad.map(String),plusP20AtOrigin: hidden.map(String)};
}
console.log(JSON.stringify([lane(17n,3n),lane(97n,5n),lane(193n,5n)],null,2));
