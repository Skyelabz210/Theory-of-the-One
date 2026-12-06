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
function spec([qx,qy],all){
 const active=reps.map(({i,w},k)=>{
  const [x,y]=xy(i), phase=r.c(qx*x+qy*y);
  const [,U,V]=probe[k], Q=PA.a(PA.s(U,BigInt(qx)),PA.s(V,BigInt(qy)));
  assert(probeW.M>2n*BigInt(Math.abs(qx)+Math.abs(qy))*B,"certified zero window");
  return {i,w,k,phase,Q};
 }).filter(({phase,Q})=>!eq(phase,Z)&&!eq(Q,Z));
 const norms=active.map(({k})=>relativeNorm[k]), L=norms.reduce(lcm,[1n,0n]);
 const factors=norms.map(n=>r.q(div(L,n),div(L,n)));
 const zl=norms.map(n=>abs(den(n))).reduce((a,b)=>a/integerGcd(a,b)*b,1n);
 const zf=norms.map(n=>(zl/den(n))**2n);
 const qAbs=BigInt(Math.abs(qx)+Math.abs(qy));
 const cap=width(2n*coeffBound(qAbs,active.reduce((a,o,j)=>a+o.w*box2(factors[j]),0n)));
 const fullCap=width(2n*coeffBoundZ(qAbs,active.reduce((a,o,j)=>a+o.w*zf[j],0n)));
 return {active,L,factors,zl,zf,cap,fullCap};
}
const specs=modes.map(spec);
function decode(k,field,fullPath,M,A){
 const {a,s,sq,m,sig,rn,embed,rd,sum}=A, [qx,qy]=modes[k], sp=specs[k];
 const res=sum(sp.active.map(({i,w,k:j,phase},h)=>{
  const [R,U,V]=field[fullPath?i:j], Q=a(s(U,BigInt(qx)),s(V,BigInt(qy)));
  assert(eq(rn(R),relativeNorm[j].map(rd)),"authentic norm");
  return s(m(m(phase,sq(m(Q,sig(R)))),embed(sp.factors[h])),w);
 }));
 return res;
}
const pi=11n;
const candidates=[17n,19n,29n,97n,113n,193n,241n,257n,337n,65537n];
const prime=candidates.find(p=>p%16n===1n&&specs.every(sp=>den(sp.L)%p!==0n)&&relativeNorm.every(n=>den(n)%p!==0n));
assert(prime!==undefined,"all four holdout characters admissible");
const hp=prime**3n, ha=arithmetic(hp), hold=one(hp,false), exactState=one(null,false);
function inverse(x,M){let a=mod(x,M),b=M,u=1n,v=0n;while(b){const q=a/b;[a,b]=[b,a-q*b];[u,v]=[v,u-q*v];}assert(a===1n,"unit");return mod(u,M);}
function power(a,n,M){let v=1n;for(;n;n>>=1n,a=mod(a*a,M))if(n&1n)v=mod(v*a,M);return v;}
let z=2n;
while(power(z,8n,prime)!==prime-1n)z++;
for(let F=prime;F<hp;F*=prime)while(power(z,16n,F*prime)!==1n)z+=F;
const chars=[1n,3n,5n,7n].map(k=>{
 const ev=j=>power(z,(k*j)%16n,hp);
 const r=mod(ev(2n)+ev(14n),hp),a=mod(ev(1n)+ev(15n),hp);
 return u=>mod(u[0]+u[1]*r+u[2]*a+u[3]*r*a,hp);
});
const result=modes.map(([qx,qy],k)=>{
 const sp=specs[k],M=sp.cap.M, A=arithmetic(M), field=one(M,true);
 for(const [j,{i}] of reps.entries())assert(field[j].every((u,t)=>eq(u,exactState[i][t].map(A.rd))),"exact full population state control");
 const raw=decode(k,field,false,M,A).map(x=>center(x,M)), d=r.q(sp.L,sp.L), fac=-64n*BigInt(qx*qx+qy*qy);
 const con=r.q(d,conj(d)), num=r.m(raw,r.embed(conj(d))), denom=fac*con[0];
 assert(con[1]===0n&&denom!==0n,"rationalized target");
 const ref=decode(k,hold,true,hp,ha);
 assert(eq(raw.map(ha.rd),ref),"full-stencil polynomial holdout");
 const physical=chars.map(E=>{
  let v=0n;
  for(const [i,[R,U,V]] of hold.entries()){
   const [x,y]=xy(i), Q=ha.a(ha.s(U,BigInt(qx)),ha.s(V,BigInt(qy)));
   const u=mod(E(Q)*inverse(E(R),hp),hp);
   v=mod(v+u*u*E(ha.c(qx*x+qy*y)),hp);
  }
  const v1=mod(v*inverse(fac,hp),hp);
  assert(v1===mod(E(num)*inverse(denom,hp),hp),"independent four scalar inverse reads");
  const altered=[num[0]+M,...num.slice(1)];
  assert(v1!==mod(E(altered)*inverse(denom,hp),hp),"signed window holdout");
  return v1.toString();
 });
 const g=integerGcd(num.reduce(integerGcd,0n),denom)*(denom<0n?-1n:1n);
 return {mode:[qx,qy],support:sp.active.length,norms: new Set(sp.active.map(({k:j})=>relativeNorm[j].join())).size, quadraticWidth:sp.cap.w,absoluteWidth:sp.fullCap.w,
 Lbits:sp.L.map(bits), LZbits:bits(sp.zl),receiverPrime:prime.toString(),physical, coeffs:num.map(x=>(x/g).toString()),denom:(denom/g).toString()};
});
console.log(JSON.stringify(result));
