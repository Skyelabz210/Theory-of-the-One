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
const den=([a,b])=>r.n2([a,b]);
const conj=([a,b])=>[a,-b];
function div(a,b){
 const d=den(b);assert(d!==0n,"zero norm");
 const n=r.q(a,conj(b));assert(n.every(x=>x%d===0n),"nonintegral exact quadratic divide");
 return n.map(x=>x/d);
}
const floor=(n,d)=>n/d-(n<0n&&n%d!==0n?1n:0n);
function round(n,d){if(d<0n)return round(-n,-d);return floor(2n*n+d,2n*d);}
function canonical(u){
 if(eq(u,z2))return u;
 const pos=([a,b])=>{
  if(a>=0n&&b>=0n)return a!==0n||b!==0n;
  if(a<=0n&&b<=0n)return false;
  return a>0n?a*a>2n*b*b:2n*b*b>a*a;
 };
 if(!pos(u))u=r.s(u,-1n);
 const nm=abs(den(u));
 // Balance both real embeddings by units up to the constant (1+sqrt(2))^2.
 while(pos(r.a(r.q(u,u),[-nm,0n])))u=r.q(u,[-1n,1n]);
 while(!pos(r.a(r.q(r.q(u,u),[3n,2n]),[-nm,0n])))u=r.q(u,[1n,1n]);
 return u;
}
function gcd(a,b){
 while(!eq(b,z2)){
  const d=den(b), n=r.q(a,conj(b)), c=n.map(x=>round(x,d));
  const rem=r.a(a,r.s(r.q(b,c),-1n));
  assert(eq(rem,z2)||abs(den(rem))<abs(d),"Euclidean descent");
  [a,b]=[b,rem];
 }
 return canonical(a);
}
const lcm=(a,b)=>canonical(r.q(div(a,gcd(a,b)),b));
const integerGcd=(a,b)=>{a=abs(a);b=abs(b);while(b)[a,b]=[b,a%b];return a;};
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
function one(M,packed){
 const A=arithmetic(M),{a,s,m,sq,rd}=A;
 const F=grid.map(i=>source(i,A));
 if(packed)return reps.map(({i})=>{
  const [x,y]=xy(i), o=[Z,Z,Z];
  for(const [ex,ey,w] of group){
   const [R,U,V]=F[at(x-ex,y-ey)], z=a(s(U,BigInt(ex)),s(V,BigInt(ey)));
   const E=a(s(sq(z),9n),s(a(sq(U),sq(V)),-3n));
   const f=s(m(R,a(a(C(32768n),s(z,768n)),E)),w);
   for(const [k,v] of [1n,BigInt(ex),BigInt(ey)].entries())o[k]=a(o[k],s(f,v));
  }
  return o;
 });
 const out=grid.map(()=>[Z,Z,Z]);
 for(const [i,[R,U,V]] of F.entries()){
  const [x,y]=xy(i), E=s(a(sq(U),sq(V)),-3n);
  for(const [ex,ey,w] of full){
   const z=a(s(U,BigInt(ex)),s(V,BigInt(ey)));
   const b=a(a(C(32768n),s(z,768n)),a(s(sq(z),9n),E));
   const f=s(m(R,b),w), k=at(x+ex,y+ey);
   for(const [j,v] of [1n,BigInt(ex),BigInt(ey)].entries())out[k][j]=a(out[k][j],s(f,v));
  }
 }
 for(let j=0;j<3;j++)assert(eq(A.sum(out.map(o=>o[j])),C(j===0?rd(256n*D):0n)),"global conservation");
 return out;
}
const B=4n*D;
const probeW=width(2n*B*B);
const center=(x,M)=>x>M/2n?x-M:x;
const probe=one(probeW.M,true), PA=arithmetic(probeW.M);
const relativeNorm=probe.map(([R])=>PA.rn(R).map(x=>center(x,probeW.M)));
const box2=([a,b])=>abs(a)+2n*abs(b);
const coeffBound=(qAbs,wSum)=>B**4n*qAbs*qAbs*wSum*2n;
const coeffBoundZ=(qAbs,wSum)=>B**8n*qAbs*qAbs*wSum*2n;

const locals=reps.map(({i})=>{
 const [x,y]=xy(i), donors=group.map(([ex,ey,w])=>{const [j,g]=map[at(x-ex,y-ey)];return {j,g,w};});
 const L=donors.reduce((a,{j})=>lcm(a,relativeNorm[j]),[1n,0n]);
 const cof=donors.map(({j})=>div(L,relativeNorm[j]));
 const H=56n*B**3n*donors.reduce((a,{w},h)=>a+w*box2(cof[h]),0n);
 return {i,donors,L,cof,H};
});
function two(M){
 const A=arithmetic(M),{s,a,m,sig,sq,n2,rn,embed}=A, input=one(M,true);
 return locals.map(({donors,cof})=>{
  const out=[Z,Z,Z];
  for(const [k,[ex,ey,w]] of group.entries()){
   const {j,g}=donors[k];
   let [R,U,V]=input[j];
   if(g&2)[U,V]=[V,U]; if(g&1)[U,V]=[s(U,-1n),s(V,-1n)];
   const z=a(s(U,BigInt(ex)),s(V,BigInt(ey)));
   const E=a(s(sq(z),9n),s(a(sq(U),sq(V)),-3n));
   const bracket=a(s(m(a(R,s(z,3n)),R),2n),E);
   const f=s(m(m(bracket,sig(R)),embed(cof[k])),w);
   for(const [t,q] of [1n,BigInt(ex),BigInt(ey)].entries())out[t]=a(out[t],s(f,q));
  }
  return out;
 });
}
const maxH=locals.reduce((a,z)=>max(a,z.H),0n), lateProbe=width(2n*maxH*maxH);
const Q=arithmetic(lateProbe.M), lp=two(lateProbe.M);
const rn2=lp.map(([R])=>Q.rn(R).map(x=>center(x,lateProbe.M)));
const specs=modes.map(([qx,qy])=>{
 const qAbs=BigInt(Math.abs(qx)+Math.abs(qy));
 const active=reps.map(({i,w},k)=>{
  const [x,y]=xy(i);return {k,i,w,phase:r.c(qx*x+qy*y)};
 }).filter(({phase,k})=>{
  const [,U,V]=lp[k];
  assert(lateProbe.M>2n*qAbs*locals[k].H,"late zero witness");
  return !eq(phase,Z)&&!eq(Q.a(Q.s(U,BigInt(qx)),Q.s(V,BigInt(qy))),Z);
 });
 const L=active.reduce((a,{k})=>lcm(a,rn2[k]),[1n,0n]);
 const cof=active.map(({k})=>{const q=div(L,rn2[k]);return r.q(q,q);});
 const H=active.reduce((a,{k,w},j)=>a+2n*qAbs**2n*locals[k].H**4n*box2(cof[j])*w,0n);
 const need=width(2n*H);
 return {active,L,cof,H,need};
});
const s=[...locals].sort((a,b)=>bits(a.L[0])-bits(b.L[0])).at(-1);
const result={probe1:probeW.w,probe2:lateProbe.w,localMaxBits:s.L.map(bits),
 pressure:specs.map(({active,L,need})=>({active:active.length,Lbits:L.map(bits),width:need.w}))};

function inverse(x,M){let a=mod(x,M),b=M,u=1n,v=0n;while(b){const q=a/b;[a,b]=[b,a-q*b];[u,v]=[v,u-q*v];}assert(a===1n,"unit");return mod(u,M);}
function power(a,n,M){let v=1n;for(;n;n>>=1n,a=mod(a*a,M))if(n&1n)v=mod(v*a,M);return v;}

function scalar(M,z,k,T){
 const ev=j=>power(z,mod(BigInt(j)*k,16n),M);
 const rootR=mod(ev(2)+ev(14),M),rootA=mod(ev(1)+ev(15),M);
 const E=([a,b,c,d])=>mod(a+b*rootR+c*rootA+d*rootR*rootA,M);
 const n72=inverse(72n,M);
 let state=grid.map(i=>source(i,r).map(E));
 const D0=inverse(16384n,M), UV0=inverse(128n,M);
 state=state.map(([a,b,c])=>[mod(a*D0,M),mod(b*UV0,M),mod(c*UV0,M)]);
 for(let j=0;j<T;j++){
  const next=grid.map(()=>[0n,0n,0n]);
  for(const [i,[R,U,V]] of state.entries()){
   const [x,y]=xy(i), inv=j?inverse(R,M):0n;
   for(const [ex,ey,w] of full){
    const Ue=BigInt(ex),Ve=BigInt(ey), q=Ue*U+Ve*V, E=9n*q*q-3n*(U*U+V*V);
    const f=mod(w*n72*(j?2n*(R+3n*q)+inv*E:R*(2n+6n*q+E)),M);
    const o=next[at(x+ex,y+ey)];
    o[0]=mod(o[0]+f,M);o[1]=mod(o[1]+Ue*f,M);o[2]=mod(o[2]+Ve*f,M);
   }
  }
  for(let h=0;h<3;h++)assert(mod(next.reduce((s,u)=>s+u[h],0n),M)===(h===0?256n:0n),"scalar conservation");
  state=next;
 }
 return {E,state,modes:modes.map(([qx,qy])=>{
  let a=0n;
  for(const [i,[R,U,V]] of state.entries()){
   const [x,y]=xy(i), q=mod((BigInt(qx)*U+BigInt(qy)*V)*inverse(R,M),M);
   a=mod(a+q*q*E(r.c(qx*x+qy*y)),M);
  }
  return mod(a*inverse(-64n*BigInt(qx*qx+qy*qy),M),M);
 })};
}
const pHold=65537n,hp=pHold**3n;
let z=2n;while(power(z,8n,pHold)!==pHold-1n)z++;
for(let F=pHold;F<hp;F*=pHold)while(power(z,16n,F*pHold)!==1n)z+=F;
const peers=[1n,3n,5n,7n].map(k=>scalar(hp,z,k,2));
const hf=two(hp);
for(const {E,state} of peers)for(const [j,{i}] of reps.entries()){
 const a=E(r.embed(r.s(locals[j].L,72n*D)));
 const iv=inverse(a,hp);
 assert(hf[j].every((u,t)=>mod(E(u)*iv,hp)===state[i][t]),"independent scalar full-population state");
}
const wide=specs.reduce((a,b)=>!a||a.w<b.need.w?b.need:a,null), fields=two(wide.M);
for(const [k,sp] of specs.entries()){
 const M=wide.M,A=arithmetic(M), [qx,qy]=modes[k];
 const raw=A.sum(sp.active.map(({phase,k:j,w},i)=>{
  const [R,U,V]=fields[j];
  assert(eq(A.rn(R),rn2[j].map(A.rd)),"late norm receipt");
  const q=A.a(A.s(U,BigInt(qx)),A.s(V,BigInt(qy)));
  return A.s(A.m(A.m(phase,A.sq(A.m(q,A.sig(R)))),A.embed(sp.cof[i])),w);
 })).map(x=>center(x,M));
 assert(raw.every(x=>abs(x)<=sp.H),"certified numerator exceeded");
 const d=r.q(sp.L,sp.L),fac=-64n*BigInt(qx*qx+qy*qy);
 for(const {E,modes:m} of peers){
  const denom=mod(fac*E(r.embed(d)),hp);
  assert(mod(E(raw)*inverse(denom,hp),hp)===m[k],"physical stress scalar holdout");
  assert(mod(E([raw[0]+M,...raw.slice(1)])*inverse(denom,hp),hp)!==m[k],"period fault rejection");
 }
 // Rationalize only the requested read, leaving the producer states in their lanes.
 const a=r.m(raw,r.embed(conj(d))), b=fac*den(d);
 const g=integerGcd(a.reduce(integerGcd,0n),b)*(b<0n?-1n:1n);
 result.pressure[k].coefficientBits=a.map(x=>bits(x/g));
 result.pressure[k].denominatorBits=bits(b/g);
 result.pressure[k].coeffs=a.map(x=>(x/g).toString());
 result.pressure[k].denom=(b/g).toString();
 result.pressure[k].scalarCheck=peers.map(x=>x.modes[k].toString());
}
console.log(JSON.stringify(result));
