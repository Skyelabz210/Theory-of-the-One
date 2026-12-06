const degree=process.argv[2]===undefined?16:Number(process.argv[2]);
const grid=Array.from({length:256},(_,i)=>i);
const at=(x,y)=>((x&15)<<4)+(y&15), xy=i=>[i>>4,i&15];
const modes=[[3,3],[-1,1]], full=[], group=[], p=11n;
const assert=(x,msg)=>{if(!x)throw Error(msg);};
for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++){
 group.push([x,y,BigInt((x===0?4:1)*(y===0?4:1))]);
 for(let z=-1;z<=1;z++){
  const r=x*x+y*y+z*z;if(r<3)full.push([x,y,r===0?12n:r===1?2n:1n]);
 }
}
const Z=[0n,0n,0n,0n], z2=[0n,0n], C=a=>[a,0n,0n,0n], R2=a=>[a,0n];
const eq=(a,b)=>a.every((x,i)=>x===b[i]), abs=x=>x<0n?-x:x;
const bits=x=>abs(x).toString(2).length, mod=(x,m)=>(x%m+m)%m;
const max=(a,b)=>a>b?a:b;
function width(b,p=11n){let M=1n,w=0;for(;M<=b;M*=p)w++;return {M,w};}
function arithmetic(M){
 const rd=x=>M?mod(x,M):x;
 const a=(u,v)=>u.map((x,i)=>rd(x+v[i])), s=(u,k)=>u.map(x=>rd(x*k));
 const q=([u,v],[x,y])=>[rd(u*x+2n*v*y),rd(u*y+v*x)];
 const m=(u,v)=>{
  const ue=u.slice(0,2),uo=u.slice(2),ve=v.slice(0,2),vo=v.slice(2);
  return [...a(q(ue,ve),q([2n,1n],q(uo,vo))),...a(q(ue,vo),q(uo,ve))];
 };
 const sig=([a,b,c,d])=>[a,b,rd(-c),rd(-d)], n2=([a,b])=>rd(a*a-2n*b*b);
 const rn=u=>{const h=m(u,sig(u));assert(eq(h.slice(2),z2),"relative norm");return h.slice(0,2);};
 const sq=u=>m(u,u), sum=u=>u.reduce(a,Z), embed=u=>[...u,...z2];
 const alpha=[0n,0n,1n,0n], cs=[C(2n),alpha];
 for(let i=2;i<16;i++)cs.push(a(m(alpha,cs[i-1]),s(cs[i-2],-1n)));
 const c=k=>cs[k&15], sn=k=>c(4-k);
 return {rd,a,s,q,m,sig,n2,rn,sq,sum,embed,c,sn};
}
const r=arithmetic(null), D=16384n*128n**2n*72n;
const floor=(n,d)=>n/d-(n<0n&&n%d!==0n?1n:0n);
const map=grid.map(()=>null), reps=[];
function tr(i,g){let [x,y]=xy(i);if(g&2)[x,y]=[y+8,x+8];if(g&1)[x,y]=[-x,-y];return at(x,y);}
for(const i of grid)if(!map[i]){
 const id=reps.length,members=new Set();
 for(let g=0;g<4;g++){const j=tr(i,g);members.add(j);if(!map[j])map[j]=[id,g];}
 reps.push({i,w:BigInt(members.size)});
}
function source(i,A){
 const [x,y]=xy(i), {a,s,c,sn}=A;
 const rho=a(C(16384n),s(a(c(3*x+3*y),s(c(y-x),9n)),-3n));
 const u=a(s(sn(x+2*y),2n),sn(2*x+y)),v=s(a(sn(x+2*y),s(sn(2*x+y),2n)),-1n);
 return [rho,u,v];
}

const n=typeof degree==="number"?degree:16, T=4, base=t=>128n*72n**BigInt(t), H=4096n;
assert(Number.isSafeInteger(n)&&n>=3,"integer degree >= 3");
const cap=width(512n*(base(T)*H)**BigInt(n)), P=cap.M, hp=193n**3n, B=1n<<160n;
function run(period,packed){
 const A=arithmetic(period),{a,s,m,rd}=A, zero=()=>Array(n+1).fill(Z);
 const add=(f,g)=>f.map((v,j)=>a(v,g[j]));
 function mul(f,g){
  const u=zero();
  for(let i=0;i<=n;i++)if(!eq(f[i],Z))for(let j=0;j<=n-i;j++)if(!eq(g[j],Z))u[i+j]=a(u[i+j],m(f[i],g[j]));
  return u;
 }
 function inv(f){
  assert(eq(f[0],C(1n)),"unit constant");
  const out=zero();out[0]=C(1n);
  for(let k=1;k<=n;k++){
   let v=Z;
   for(let i=1;i<=k;i++)if(!eq(f[i],Z)&&!eq(out[k-i],Z))v=a(v,m(f[i],out[k-i]));
   out[k]=s(v,-1n);
  }
  return out;
 }
 const acc=(f,g,z)=>{if(z)for(let i=0;i<=n;i++)f[i]=a(f[i],s(g[i],z));};
 const sites=packed?reps.map(v=>v.i):grid;
 let state=sites.map(i=>{
  const [dens,u,v]=source(i,A), off=a(dens,C(rd(-16384n)));
  const R=zero(),U=zero(),V=zero();
  R[0]=C(1n);R[2]=off;U[1]=u;U[3]=m(off,u);V[1]=v;V[3]=m(off,v);
  return [R,U,V];
 });
 const archive=[state], growth=zero().map((_,i)=>i?rd(72n**BigInt(i-1)):1n);
 for(let t=0;t<T;t++){
  const cache=state.map(([R,U,V])=>{
   const ri=inv(R);
   return [R,U,V,mul(mul(U,U),ri),mul(mul(V,V),ri),mul(mul(U,V),ri)];
  });
  state=sites.map(i=>{
   const [x,y]=xy(i),next=[zero(),zero(),zero()];
   for(const [dx,dy,w] of packed?group:full){
    const j=at(x-dx,y-dy), [k,g]=packed?map[j]:[j,0];
    const [R,Us,Vs,Xs,Ys,W]=cache[k], sign=g&1?-1n:1n;
    const [u,v,X,Y]=(g&2)?[Vs,Us,Ys,Xs]:[Us,Vs,Xs,Ys];
    const ex=BigInt(dx),ey=BigInt(dy), f=zero();
    acc(f,R,2n*w);acc(f,u,6n*ex*w*sign);acc(f,v,6n*ey*w*sign);
    acc(f,X,(9n*ex*ex-3n)*w);acc(f,Y,(9n*ey*ey-3n)*w);acc(f,W,18n*ex*ey*w);
    acc(next[0],f,1n);acc(next[1],f,ex);acc(next[2],f,ey);
   }
   assert(eq(next[0][0],C(rd(72n)))&&eq(next[1][0],Z)&&eq(next[2][0],Z),"constant state");
   next[0][0]=C(1n);
   return next.map(row=>row.map((u,i)=>s(u,growth[i])));
  });
  archive.push(state);
 }
 const final=state.map(([R,U,V])=>{const I=inv(R);return [mul(U,I),mul(V,I)];});
 const pressure=modes.map(([qx,qy])=>{
  const res=zero();
  for(const [j,i] of sites.entries()){
   const [x,y]=xy(i), cos=A.c(qx*x+qy*y), [U,V]=final[j];
   const q=U.map((u,k)=>a(s(u,BigInt(qx)),s(V[k],BigInt(qy))));
   acc(res,mul(q,q).map(u=>m(u,cos)),packed?reps[j].w:1n);
  }
  return res;
 });
 return {archive,pressure};
}
const pack=run(P,true), peer=run(hp,false), Ah=arithmetic(hp);
const lift=x=>x>P/2n?x-P:x;
let checks=0;
for(let t=0;t<=T;t++)for(const i of grid){
 const [j,g]=map[i], f=pack.archive[t][j], h=peer.archive[t][i];
 for(let k=0;k<3;k++)for(let q=0;q<=n;q++){
  const sign=k===0||!(g&1)?1n:-1n, k2=k&&(g&2)?3-k:k;
  assert(eq(f[k2][q].map(x=>mod(sign*lift(x),hp)),h[k][q]),"independent full-population coefficient");
  checks++;
 }
}
for(let t=0;t<=T;t++)for(let q=0;q<=n;q++)for(let k=0;k<3;k++){
 const v=peer.archive[t].reduce((x,o)=>Ah.a(x,o[k][q]),Z);
 assert(eq(v,C(k===0&&q===0?256n:0n)),"coefficient conservation");
}
const Q=pack.pressure.map((row,k)=>row.map((u,j)=>{
 const v=u.map(lift);
 assert(v.every((a,i)=>mod(a,hp)===peer.pressure[k][j][i]),"pressure holdout");
 assert(mod(v[0]+P,hp)!==peer.pressure[k][j][0],"period fault");
 return v;
}));
const cf=(x,y)=>(x+y-1n)/y, sum=xs=>xs.reduce((a,b)=>a+b,0n);
const mulUp=(x,y)=>cf(x*y,B), divUp=(x,y)=>cf(x*B,y);
const coeffBox=([a,b,c,d])=>abs(a)+2n*abs(b)+2n*abs(c)+3n*abs(d);
function coeffs(t,k,beta){
 return Array.from({length:n+1},(_,j)=>{
  if(j===0)return 0n;
  const mx=pack.archive[t].reduce((a,o)=>max(a,coeffBox(o[k][j].map(lift))),0n);
  return cf(mx*B*beta**BigInt(j),base(t)**BigInt(j));
 });
}
const sc=({p,e},q)=>({p:p.map(x=>x*q),e:e*q});
const plus=(a,b)=>({p:a.p.map((x,i)=>x+b.p[i]),e:a.e+b.e});
function products(a,b){
 const p=Array(n+1).fill(0n);let tail=0n;
 for(let i=0;i<=n;i++)for(let j=0;j<=n;j++){
  const q=mulUp(a.p[i],b.p[j]);
  if(i+j<=n)p[i+j]+=q;else tail+=q;
 }
 return {p,e:tail+mulUp(sum(a.p),b.e)+mulUp(sum(b.p),a.e)+mulUp(a.e,b.e)};
}
function inverseMajorant(R){
 const a=R.p,d=sum(a)+R.e;
 assert(d<B,"series norm guard");
 const lo=Array(n+1).fill(0n),up=[...lo];
 lo[0]=B;up[0]=B;
 for(let k=1;k<=n;k++){
  lo[k]=sum(Array.from({length:k},(_,i)=>a[i+1]*lo[k-i-1]/B));
  up[k]=sum(Array.from({length:k},(_,i)=>mulUp(a[i+1],up[k-i-1])));
 }
 const e=divUp(B,B-d)-sum(lo);
 assert(e>=0n,"reciprocal tail");
 return {p:up,e};
}
function envelope(beta){
let tail=[0n,0n,0n], records=[];
for(let t=0;t<=T;t++){
 const [R,U,V]=tail.map((e,k)=>({p:coeffs(t,k,beta),e})), inv=inverseMajorant(R);
 
 const delta=sum(R.p)+R.e,j=[U,V].map(u=>sum(u.p)+u.e);
 assert(3n*(j[0]*j[0]+j[1]*j[1])<(B-delta)**2n,"positive equilibria in each real embedding");
 records.push({step:t,rhoDelta:delta.toString(),momNorms:j.map(String),stateTailBound:tail.map(String)});
 if(t===T){
  for(const [k,[qx,qy]] of modes.entries()){
   const v=products(plus(sc(U,BigInt(Math.abs(qx))),sc(V,BigInt(Math.abs(qy)))),inv);
   const tailP=cf(8n*products(v,v).e,BigInt(qx*qx+qy*qy));
   records.at(-1)["pressureTail"+k]=[tailP.toString()];
   
   const norm=cf(8n*(sum(products(v,v).p)+products(v,v).e),BigInt(qx*qx+qy*qy));
   if(beta===2n)assert(12n*norm<B,"radius-two pressure norm < 1/12");
   records.at(-1)["pressureNorm"+k]=norm.toString();
  }
  break;
 }
 let next=[0n,0n,0n];
 for(const [dx,dy,w] of group){
  const x=BigInt(dx),y=BigInt(dy),q=plus(sc(U,abs(x)),sc(V,abs(y)));
  const nonlinear=plus(plus(sc(products(U,U),abs(9n*x*x-3n)),sc(products(V,V),abs(9n*y*y-3n))),sc(products(U,V),18n*abs(x*y)));
  const error=w*(2n*R.e+6n*q.e+products(nonlinear,inv).e);
  next[0]+=error;next[1]+=abs(x)*error;next[2]+=abs(y)*error;
 }
 tail=next.map(x=>cf(x,72n));
}
return records;
}
const result={width:cap.w,degree:n,steps:T,majorantScale:B.toString(),intervalScale:(1n<<260n).toString(),checks,records:envelope(1n),radius2:envelope(2n),
 targets:Q.map((row,k)=>({coefficients:row.reduce((u,v,j)=>r.a(u,r.s(v,base(T)**BigInt(n-j))),Z).map(String),
 denominator:(-64n*BigInt(modes[k][0]**2+modes[k][1]**2)*base(T)**BigInt(n)).toString()}))};
const W=1n<<260n, ce=(a,b)=>-floor(-a,b);
const toI=(a,b=1n)=>b<0n?toI(-a,-b):[floor(a*W,b),ce(a*W,b)];
const sumI=([a,b],[c,d])=>[a+c,b+d];
function prodI([a,b],[c,d]){
 const x=[a*c,a*d,b*c,b*d];
 return [floor(x.reduce((a,b)=>a<b?a:b),W),ce(x.reduce((a,b)=>a>b?a:b),W)];
}
function isqrt(x){
 if(x<2n)return x;let u=1n<<BigInt(((bits(x)+1)>>1));
 for(;;){const v=(u+x/u)/2n;if(v>=u)return u;u=v;}
}
function radical([a,b]){
 const u=isqrt(a*W), v=isqrt(b*W);
 return [u,v+(v*v===b*W?0n:1n)];
}
const D2=radical(toI(2n)), Al=radical(sumI(toI(2n),D2));
const basis=[toI(1n),D2,Al,prodI(D2,Al)];
result.realIntervals=result.targets.map(({coefficients,denominator},k)=>{
 const val=coefficients.reduce((a,x,i)=>sumI(a,prodI(basis[i],toI(BigInt(x),BigInt(denominator)))),[0n,0n]);
 const t=BigInt(result.records.at(-1)["pressureTail"+k][0])*(1n<<100n);
 return [val[0]-t,val[1]+t].map(String);
});
console.log(JSON.stringify(result));

