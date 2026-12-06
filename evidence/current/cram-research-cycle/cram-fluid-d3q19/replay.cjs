
"use strict";
const mod=(x,p)=>(x%p+p)%p, abs=x=>x<0n?-x:x;
const assert=(x,m)=>{if(!x)throw Error(m)}, sum=a=>a.reduce((a,b)=>a+b,0n);
const floor=(x,d)=>(x-mod(x,d))/d, round=(x,d)=>floor(2n*x+d,2n*d);
function inv(a,p){let [r,s,u,v]=[p,mod(a,p),0n,1n];while(s){const q=r/s;[r,s,u,v]=[s,r-q*s,v,u-q*v]}assert(r===1n,"nonunit");return mod(u,p)}
const c=[[1,0,0],[0,1,0],[0,0,1],[1,1,0],[1,-1,0],[1,0,1],[1,0,-1],[0,1,1],[0,1,-1]];
const pairs=c.map(a=>a.map(BigInt)), weights=c.map((_,i)=>i<3?2n:1n);
const v=[[0,0,0],...c.flatMap(a=>[a,a.map(x=>-x)])], vb=v.map(a=>a.map(BigInt));
const dot=(a,b)=>sum(a.map((x,k)=>x*b[k]));
const N=8, size=N**3, T=32, center=10000n, D=center**3n;
const ps=[7n,11n,13n,19n,23n,29n,31n,37n,17n], check=ps.length-1;
const narrow=[7n,11n,13n,19n];
const wideP=ps.slice(0,check).reduce((a,p)=>a*p,1n);
const crt=(mods)=>{
 const M=mods.reduce((a,p)=>a*p,1n);
 const u=mods.map(p=>M/p*inv(M/p,p));
 return {M,read:r=>mod(dot(r,u),M)};
};
const wide=crt(ps.slice(0,check)), nFrame=crt(narrow);
const signed=(r,M)=>r>M/2n?r-M:r;
const dRead=r=>signed(wide.read(r.slice(0,check)),wide.M);
const nRead=r=>signed(nFrame.read(r.slice(0,4)),nFrame.M);
const ix=(x,y,z)=>((x+8)&7)*64+((y+8)&7)*8+((z+8)&7);
const destinations=Array.from({length:size},(_,j)=>v.map(([x,y,z])=>ix((j>>6)+x,((j>>3)&7)+y,(j&7)+z)));
function stream(a){
 const b=a.map(()=>Array(19));
 for(let j=0;j<size;j++)for(let k=0;k<19;k++)b[destinations[j][k]][k]=a[j][k];
 return b;
}
const trig=[0n,707n,1000n,707n,0n,-707n,-1000n,-707n];
const sn=x=>trig[x&7], cs=x=>sn(x+2);
const initial=Array.from({length:size},(_,i)=>{
 const x=i>>6,y=(i>>3)&7,z=i&7;
 const d=round(100n*cs(x)*cs(y)*cs(z),1000n**3n);
 const j=[round(300n*sn(x)*cs(y)*cs(z),1000n**3n),round(-300n*cs(x)*sn(y)*cs(z),1000n**3n),0n];
 const r=center+d;
 const a=[0n,...pairs.flatMap((_,k)=>{
  const u=round(r*weights[k],36n);
  return k<3?[u+j[k],u]:[u,u];
 })];a[0]=r-sum(a);
 assert(a.every(x=>x>=0n),"nonnegative input");
 return a;
});
const m=s=>[sum(s),...[0,1,2].map(k=>sum(s.map((f,i)=>f*vb[i][k])))];
const pro=j=>[j[0]*j[0],j[1]*j[1],j[2]*j[2],j[0]*j[1],j[0]*j[2],j[1]*j[2]];
const productAt=(a,j)=>[a[0]*j[0],a[1]*j[1],a[2]*j[2],a[0]*j[1],a[0]*j[2],a[1]*j[2]];
const form=(c,q)=> c[0]*c[0]*q[0]+c[1]*c[1]*q[1]+c[2]*c[2]*q[2]+2n*(c[0]*c[1]*q[3]+c[0]*c[2]*q[4]+c[1]*c[2]*q[5]);
function diff(j){
 let d=pairs.map((c,k)=>k<3?0n:round(dot(c,j),6n));
 for(let k=0;k<3;k++)d[k]=j[k]-sum(d.map((x,i)=>x*pairs[i][k]));
 return d;
}
const output=(r,s,d)=>[r-sum(s),...s.flatMap((x,k)=>[(x+d[k])/2n,(x-d[k])/2n])];
function scalar(a,definition){
 const [r,...j]=m(a), raw=pro(j), ds=diff(j);
 const q=definition==="one-round"?raw:raw.map((x,i)=>round(x,r));
 const den=definition==="one-round"?r:1n;
 const S=pairs.map((c,k)=>{
   const num=weights[k]*(2n*r*den+9n*form(c,q)-3n*sum(q.slice(0,3)));
   return ds[k]+2n*floor(num+36n*den*(1n-ds[k]),72n*den);
 });
 const b=output(r,S,ds);
 assert(b.every(x=>x>=0n)&&m(b).every((x,k)=>x===m(a)[k]),"scalar conservation or positivity");
 return b;
}
const inD=ps.map(p=>inv(D,p)), in72=ps.map(p=>inv(72n,p)), in2=ps.map(p=>inv(2n,p));
const poly=(d,p)=>mod(center*center-center*d+d*d,p);
function readField(r,lo,hi,label,useNarrow){
 const x=dRead(r);
 assert(x>=lo&&x<=hi,"bounds "+label);
 assert(mod(x-r[check],17n)===0n,"held-out "+label);
 if(useNarrow)assert(x===nRead(r),"four-lane narrow "+label);
 return x;
}
function collision(a,stat){
 const mm=a.map(m);
 const d=readField(mm.map(a=>a[0]-center),-500n,500n,"density offset",true);
 const r=d+center;
 const j=[0,1,2].map(k=>readField(mm.map(a=>a[k+1]),-1000n,1000n,"momentum",true));
 if(abs(d)>stat.maxD)stat.maxD=abs(d);
 for(const x of j)if(abs(x)>stat.maxJ)stat.maxJ=abs(x);
 const rem=pro(j).map((x,i)=>{
   if(x<0n)stat.negativeProducts++;
   return mod(mod(x,D)*poly(d,D)+D/2n,D);
 });
 const tr=ps.map((p,k)=>{
   const jLane=mm[k].slice(1);
   return productAt(jLane,jLane).map((x,i)=>mod((mod(x,p)*poly(d,p)+D/2n-rem[i])*inD[k],p));
 });
 const q=rem.map((_,i)=>readField(tr.map(t=>t[i]),-110n,110n,"tensor component",true));
 const ds=diff(j);
 const rem72=pairs.map((c,i)=>mod(weights[i]*(2n*r+9n*form(c,q)-3n*sum(q.slice(0,3)))+36n*(1n-ds[i]),72n));
 const sr=ps.map((p,k)=>pairs.map((c,i)=>{
    const u=tr[k], a=weights[i]*(2n*mm[k][0]+9n*form(c,u)-3n*sum(u.slice(0,3)))+36n*(1n-ds[i]);
    return mod(ds[i]+2n*(a-rem72[i])*in72[k],p);
 }));
 const S=pairs.map((_,i)=>readField(sr.map(s=>s[i]),0n,9500n,"pair total",true));
 assert(r-sum(S)>=0n&&S.every((x,i)=>x>=abs(ds[i])&&mod(x-ds[i],2n)===0n),"positivity or parity");
 return ps.map((p,k)=>[mod(mm[k][0]-sum(sr[k]),p),...sr[k].flatMap((x,i)=>[mod((x+ds[i])*in2[k],p),mod((x-ds[i])*in2[k],p)])]);
}
function control(){
 const L=-9000n,H=8017n;
 assert(narrow.slice(0,3).every(p=>mod(H-L,p)===0n)&&mod(H-L,19n)!==0n&&mod(H-L,17n)===0n,"F05 full window alias");
 const x=25n, z=narrow.map(p=>mod(x,p));
 // Single channel fault with false source inside the checked small window:
 // on this frame that cannot happen, so either range or checksum rejects.
 let caught=0;
 for(let i=0;i<4;i++)for(let k=1n;k<narrow[i];k++){
  const e=z.slice();e[i]=mod(e[i]+k,narrow[i]);
  const y=signed(nFrame.read(e),nFrame.M);
  if(abs(y)>1000n||mod(y-x,17n)!==0n)caught++;
 }
 assert(caught===46,"missed narrow fault");
 return {fullWindowCollision:[String(L),String(H)],narrowFaultsCaught:caught};
}
function run(laneOnly){
 let f=ps.map(p=>initial.map(a=>a.map(x=>x%p))), scalarRef=initial, oneRound=initial;
 const stat={maxD:0n,maxJ:0n,negativeProducts:0}, mass=sum(initial.flat());
 assert(wideP>2n*mass,"wide independent moment capacity");
 let laneChecks=0, firstDifference=null;
 for(let t=1;t<=T;t++){
  const g=ps.map(()=>[]);
  for(let i=0;i<size;i++){
   const h=collision(f.map(x=>x[i]),stat);
   for(let k=0;k<ps.length;k++)g[k].push(h[k]);
  }
  f=g.map(stream);
  if(!laneOnly){
   scalarRef=stream(scalarRef.map(a=>scalar(a,"two-round")));
   oneRound=stream(oneRound.map(a=>scalar(a,"one-round")));
   for(let k=0;k<ps.length;k++)for(let i=0;i<size;i++)for(let l=0;l<19;l++){
    assert(f[k][i][l]===mod(scalarRef[i][l],ps[k]),"lane vs exact reciprocal");laneChecks++;
   }
   if(!firstDifference)for(let i=0;i<size&&!firstDifference;i++)for(let l=0;l<19;l++)
    if(scalarRef[i][l]!==oneRound[i][l]){firstDifference={step:t,cell:i,lane:l,twoRound:String(scalarRef[i][l]),oneRound:String(oneRound[i][l])};break}
  }
 }
 const out=initial.map((a,i)=>a.map((_,j)=>readField(f.map(x=>x[i][j]),0n,mass,"endpoint",false)));
 const mm=out.map(m), m0=initial.map(m);
 for(let k=0;k<4;k++)assert(sum(mm.map(x=>x[k]))===sum(m0.map(x=>x[k])),"global invariant");
 if(!laneOnly)assert(out.every((a,i)=>a.every((x,k)=>x===scalarRef[i][k])),"endpoint");
 let digest=14695981039346656037n;
 for(const row of out)for(const x of row)digest=((digest^x)*1099511628211n)&((1n<<64n)-1n);
 const maxErr=laneOnly?null:out.reduce((e,a,i)=>a.reduce((m,x,k)=>abs(x-oneRound[i][k])>m?abs(x-oneRound[i][k]):m,e),0n);
 return {laneOnly,grid:"8x8x8",steps:T,cells:size,collisions:T*size,tensorReads:6*T*size,endpoint:size*19,laneChecks,maxOffset:String(stat.maxD),maxMomentum:String(stat.maxJ),negativeTensorProducts:stat.negativeProducts,mass:String(mass),momentum:[1,2,3].map(k=>String(sum(mm.map(x=>x[k])))),firstDifference,maxEndpointErrorVsOneRound:maxErr===null?null:String(maxErr),endpointFingerprint:digest.toString(16),controls:control(),sample:out[0].map(String)};
}

console.log(JSON.stringify(run(process.argv.includes('--lane-only')),null,2));
