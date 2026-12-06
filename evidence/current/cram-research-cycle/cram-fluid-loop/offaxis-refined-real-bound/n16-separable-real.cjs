"use strict";

const assert=require("node:assert/strict");
const P=96n, B=1n<<P, N=16, K=4;
function floor(a,b){assert(b>0n);return a/b-(a<0n&&a%b!==0n?1n:0n);}
const ceil=(a,b)=>-floor(-a,b);
const I=(a,b=1n)=>[floor(a*B,b),ceil(a*B,b)];
const add=(u,v)=>[u[0]+v[0],u[1]+v[1]];
const neg=u=>[-u[1],-u[0]];
const sub=(u,v)=>add(u,neg(v));
const min=a=>a.reduce((a,b)=>a<b?a:b);
const max=a=>a.reduce((a,b)=>a>b?a:b);
const S=(u,a,b=1n)=>a<0n?S(neg(u),-a,b):[floor(a*u[0],b),ceil(a*u[1],b)];
function mul([a,b],[c,d]){const t=[a*c,a*d,b*c,b*d];return [floor(min(t),B),ceil(max(t),B)];}
function sq([a,b]){const c=a*a,d=b*b;return [a<=0n&&b>=0n?0n:floor(min([c,d]),B),ceil(max([c,d]),B)];}
function div([a,b],[c,d]){
 assert(c>0n);
 return [floor(a*B,a<0n?c:d),ceil(b*B,b<0n?d:c)];
}
function isqrt(a){
 assert(a>=0n);if(a<2n)return a;
 let x=a;
 for(;;){const y=(x+a/x)>>1n;if(y>=x)return x;x=y;}
}
function root([a,b]){const c=isqrt(a*B),d=isqrt(b*B);return [c,d+(d*d===b*B?0n:1n)];}
const theSin=S(root(sub(I(2n),root(I(2n)))),1n,2n);
const theCos=S(root(add(I(2n),root(I(2n)))),1n,2n);
const phases=[[I(1n),I(0n)]];
for(let i=0;i<15;i++){
 const [a,b]=phases.at(-1);
 phases.push([sub(mul(a,theCos),mul(b,theSin)),add(mul(a,theSin),mul(b,theCos))]);
}
const ids=Array.from({length:N*N},(_,i)=>i);
const xy=i=>[i>>4,i&15];
const id=(x,y)=>((x&15)<<4)+(y&15);
const sum=a=>a.reduce(add,I(0n));
function op(f,k,d){
 return ids.map(i=>{
  const [x,y]=xy(i), minus=d===0?id(x-1,y):id(x,y-1), plus=d===0?id(x+1,y):id(x,y+1);
  const edge=k%2?sub(f[minus],f[plus]):add(f[minus],f[plus]);
  return S(k===0?add(edge,S(f[i],4n)):edge,1n,6n);
 });
}
const sep=(f,k,l)=>op(op(f,l,1),k,0);
function step(state){
 const [r,j,k]=state;
 const xx=ids.map(i=>div(sq(j[i]),r[i])), yy=ids.map(i=>div(sq(k[i]),r[i])), xy=ids.map(i=>div(mul(j[i],k[i]),r[i]));
 const steady=ids.map(i=>sub(r[i],S(add(xx[i],yy[i]),3n,2n)));
 return [[0,0],[1,0],[0,1]].map(([h,l])=>{
  const xx2=sep(xx,h+2,l), yy2=sep(yy,h,l+2), cross=sep(xy,h+1,l+1);
  const first=sep(steady,h,l), linearX=sep(j,h+1,l), linearY=sep(k,h,l+1);
  return ids.map(i=>sum([first[i],S(add(linearX[i],linearY[i]),3n),S(add(xx2[i],yy2[i]),9n,2n),S(cross[i],9n)]));
 });
}
function run(g){
 const sgn=g%4===1?1n:-1n;
 const cos=k=>phases[(g*k)&15][0], sin=k=>S(phases[(g*k)&15][1],sgn);
 const r=[],j=[],k=[];
 for(const i of ids){
  const [x,y]=xy(i);
  const d=sub(I(1n),S(add(cos(3*x+3*y),S(cos(y-x),9n)),3n,8192n));
  const u=S(add(S(sin(x+2*y),2n),sin(2*x+y)),1n,64n);
  const v=S(add(sin(x+2*y),S(sin(2*x+y),2n)),-1n,64n);
  r.push(d);j.push(mul(d,u));k.push(mul(d,v));
 }
 function pressure(fields){
  return [[3,3],[-1,1]].map(([qx,qy])=>{
   const [d,xj,yj]=fields;
   const vals=ids.map(i=>{
    const [x,y]=xy(i), para=add(S(xj[i],BigInt(qx)),S(yj[i],BigInt(qy)));
    return mul(sq(div(para,d[i])),cos(qx*x+qy*y));
   });
   // Physical velocity is 2 lattice units; the cosine pressure coefficient
   // is -2 mean[(q·u)² cos]/|q|², hence the scale -8 below.
   return S(sum(vals),-8n,BigInt(N*N*(qx*qx+qy*qy)));
  });
 }
 const launch=pressure([r,j,k]);
 for(let i=0;i<2;i++){
  const x=-((i===0?1n:9n)*B/2048n);
  assert(launch[i][0]<=x&&x<=launch[i][1],"exact launch stress coefficient");
 }
 let fields=[r,j,k], lowerDensity=r.reduce((a,b)=>min([a,b[0]]),2n*B);
 let upperLatticeSpeed2=0n;
 for(let t=0;t<=K;t++){
  for(const i of ids){
   lowerDensity=min([lowerDensity,fields[0][i][0]]);
   const sx=sq(div(fields[1][i],fields[0][i]));
   const sy=sq(div(fields[2][i],fields[0][i]));
   upperLatticeSpeed2=max([upperLatticeSpeed2,sx[1]+sy[1]]);
  }
  for(let j=0;j<3;j++){
   const v=sum(fields[j]), tar=j===0?256n*B:0n;
   assert(v[0]<=tar&&tar<=v[1]);
  }
  if(t<K)fields=step(fields);
 }
 // Every equilibrium population is positive: the bracket has
 // 1+3z+4.5z^2 >= 1/2, and 1.5 |u|² < 1/2.
 assert(lowerDensity>0n&&3n*upperLatticeSpeed2<B);
 const targets=pressure(fields);
 return {g,lowerDensity:String(lowerDensity),upperLatticeSpeed2:String(upperLatticeSpeed2),targets:targets.map(t=>t.map(String))};
}
const result=[1,3,5,7].map(run);
const lookup=g=>result.find(r=>r.g===g);
for(const [mode,order] of [[0,[7,1,3,5]],[1,[1,7,5,3]]]){
 for(let i=1;i<order.length;i++)
  assert(BigInt(lookup(order[i-1]).targets[mode][1])<BigInt(lookup(order[i]).targets[mode][0]),"conjugate ordering");
 for(const g of order)assert(BigInt(lookup(g).targets[mode][1])<0n,"negative in all four embeddings");
}
assert(BigInt(lookup(1).targets[1][1])*1000n < -B,"physical negative threshold");
for(const g of [3,5,7])assert(BigInt(lookup(g).targets[1][0])*1000n > -B,"other conjugates on other side of threshold");
for(let j=0;j<2;j++)for(let a=0;a<4;a++)for(let b=a+1;b<4;b++){
 const [x,y]=result[a].targets[j].map(BigInt),[s,t]=result[b].targets[j].map(BigInt);
 assert(y<s||t<x,"disjoint conjugate enclosures");
}
console.log(JSON.stringify({intervalScale:"2^96",result},null,2));
