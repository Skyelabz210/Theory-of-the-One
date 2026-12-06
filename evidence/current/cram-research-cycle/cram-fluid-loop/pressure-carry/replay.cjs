const emit=x=>console.log(JSON.stringify(x,null,2));

"use strict";
const mod=(a,p)=>(a%p+p)%p,abs=x=>x<0n?-x:x;
const fl=(a,p)=>(a-mod(a,p))/p,ce=(a,p)=>-fl(-a,p);
const assert=(x,m)=>{if(!x)throw Error(m)};
const p=[7n,11n,13n,19n,17n], M=19019n, B=1000n, W=1n<<192n;
function iv(a,p){for(let i=1n;i<p;i++)if(mod(a*i,p)===1n)return i;throw Error("nonunit")}
const basis=p.slice(0,4).map(x=>M/x*iv(M/x,x));
const tr=(a,k)=>a.reduce((s,x,i)=>s+x*k[i],0n);
function lift(v){
 let x=mod(tr(v.slice(0,4),basis),M);
 if(x>M/2n)x-=M;
 assert(abs(x)<=B&&mod(x,17n)===v[4],"range/check rejection");return x
}
const add=([a,b],[c,d])=>[a+c,b+d],neg=([a,b])=>[-b,-a];
const scale=([a,b],m)=>m>=0n?[a*m,b*m]:[b*m,a*m];
const div=([a,b],d)=>[fl(a,d),ce(b,d)];
function exactStep(f,b){
 const g=f.map(([d,j])=>{
  const [r,s]=add(d,[b*W,b*W]);assert(r>0n,"pressure reference positivity");
  const [x,y]=j,X=x*x,Y=y*y;
  const a=x<=0n&&y>=0n?0n:(X<Y?X:Y), A=X>Y?X:Y;
  const q=add(div(add(d,scale(j,-3n)),6n),[fl(a,2n*s),ce(A,2n*r)]);
  return [q,add(q,j)];
 });
 return f.map(([d,j],i)=>{
  const l=(i+f.length-1)%f.length,r=(i+1)%f.length;
  const plus=g[l][1], minus=g[r][0];
  return [add(add(d,neg(add(...g[i]))),add(plus,minus)),add(plus,neg(minus))];
 });
}
function run(N,P,input,T,initialJ=input.map(()=>0n)){
 const b=10000n*P,D=b**3n,G=6n*D, inv=p.map(m=>iv(G,m));
 let ref=input.map((d,i)=>[[d*W,d*W],[initialJ[i]*W,initialJ[i]*W]]), lanes=p.map(m=>input.map((d,i)=>[mod(d,m),mod(initialJ[i],m)]));
 const totalJ=initialJ.reduce((a,b)=>a+b,0n),alt=a=>a.reduce((z,x,i)=>z+(i%2?-x:x),0n), C=alt(initialJ);
 let parked=input.map(()=>G/2n), errD=0n,errJ=0n,maxIntWidth=0n,first=null, initial=input.reduce((x,y)=>x+y,0n);
 let sampled=[];
 const poly=d=>b*b-b*d+d*d;
 for(let t=1;t<=T;t++){
  const live=input.map((_,i)=>[lift(lanes.map(a=>a[i][0])),lift(lanes.map(a=>a[i][1]))]);
  const old=parked;
  parked=live.map(([d,j],i)=>mod((d-3n*j)*D+3n*j*j*poly(d)+old[i],G));
  const quo=lanes.map((a,k)=>live.map((_,i)=>{
   const [d,j]=a[i],m=p[k], n=(d-3n*j)*D+3n*j*j*poly(d)+old[i];
   return mod((n-parked[i])*inv[k],m);
  }));
  const Q=live.map((_,i)=>lift(quo.map(a=>a[i])));
  for(const [i,[d,j]] of live.entries()){
   const q=Q[i], plus=1668n*P+q+j,minus=1668n*P+q;
   assert(plus>0n&&minus>0n&&b+d>plus+minus,"group positivity");
   assert(556n*P+q>0n&&556n*P+q+j>0n&&3328n*P+d-2n*q-j>0n,"D3Q19 embedding positivity");
   const a=(d-3n*j)*D+3n*j*j*poly(d)+old[i];
   assert(a===q*G+parked[i],"quotient relation");
   const neg=(d+3n*j)*D+3n*j*j*poly(d)+old[i];
   assert(fl(neg,G)===q+j&&mod(neg,G)===parked[i],"reflection");
  }
  lanes=lanes.map((a,k)=>{
   const m=p[k],q=quo[k];
   return a.map(([d,j],i)=>{
    const l=(i+N-1)%N,r=(i+1)%N,plus=q[l]+a[l][1],minus=q[r];
    return [mod(d-2n*q[i]-j+plus+minus,m),mod(plus-minus,m)];
   });
  });
  ref=exactStep(ref,b);
  const ds=input.map((_,i)=>lift(lanes.map(a=>a[i][0]))),js=input.map((_,i)=>lift(lanes.map(a=>a[i][1])));
  if(first===null&&js.some(x=>x!==0n))first=t;
  assert(ds.reduce((x,y)=>x+y,0n)===initial&&js.reduce((x,y)=>x+y,0n)===totalJ,"global invariant");
  assert(alt(js)===(t%2?-C:C),"Nyquist invariant");
  for(let i=0;i<N;i++){
   for(let k=0;k<2;k++){
    const [lo,hi]=ref[i][k], x=[ds[i],js[i]][k]*W, gap=[abs(x-lo),abs(x-hi)].reduce((a,b)=>a>b?a:b);
    if(hi-lo>maxIntWidth)maxIntWidth=hi-lo;
    if(k===0&&gap>errD)errD=gap;if(k===1&&gap>errJ)errJ=gap;
   }
  }
  if(t<3)sampled.push({t,d:ds.map(String),j:js.map(String)});
 }
 return {N,P:String(P),T,first,maxDensityErrorUpperMillionths:String(ce(1000000n*errD,P*W)),maxMomentumErrorUpperMillionths:String(ce(1000000n*errJ,P*W)), maxEnclosureWidth2pow192:String(maxIntWidth),sampled};
}
const pulse=[1n,0n,0n,0n,0n,0n,0n,0n];
const weak=[1n,6n,36n].map(P=>run(8,P,pulse.map(x=>x*P),8));
assert(weak[0].sampled[0].j.every(x=>x==="0"),"one quantum");
assert(weak[1].sampled[0].j[1]==="1"&&weak[1].sampled[0].j[7]==="-1","six quanta");
const waves=[8,16,32].flatMap(N=>[36n,144n].map(P=>{
 const data=Array.from({length:N},(_,i)=>BigInt(i<=N/4?i:i<=3*N/4?N/2-i:i-N)*4n*P/BigInt(N));
 return run(N,P,data,N);
}));
const alternating=run(8,6n,Array(8).fill(0n),8,Array.from({length:8},(_,i)=>i%2?-1n:1n));

function linearControl(){
 let d=[1n,-1n,0n],j=[0n,0n,0n],r=j.slice(),a=d.slice(),v=j.slice();
 const initial=JSON.stringify([d,j,r].map(x=>x.map(String)));
 const history=[];
 for(let t=1;t<=6;t++){
  const n=d.map((x,i)=>x-3n*j[i]+r[i]),q=n.map(x=>fl(x,6n));r=n.map(x=>mod(x,6n));
  const step=(d,j,q,K)=>[d.map((x,i)=>K*x-2n*q[i]-K*j[i]+q[(i+2)%3]+K*j[(i+2)%3]+q[(i+1)%3]),j.map((_,i)=>q[(i+2)%3]+K*j[(i+2)%3]-q[(i+1)%3])];
  [d,j]=step(d,j,q,1n);
  [a,v]=step(a,v,a.map((x,i)=>x-3n*v[i]),6n);
  if(t===2)assert(a.every(x=>x===0n)&&v.every(x=>x===0n),"two-step linear nilpotence");
  history.push([d,j,r].map(x=>x.map(String)));
 }
 assert(JSON.stringify(history.at(-1))===initial,"period-six control");
 return {history,exactLinearVanishesAt:2,carryPeriod:6};
}
emit({weak,waves,alternating,linearNegative:linearControl()});
