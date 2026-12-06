const D=4096n*64n*64n*72n;
const c2=[[2n,0n],[0n,1n],[0n,0n],[0n,-1n],[-2n,0n],[0n,-1n],[0n,0n],[0n,1n]];
const c=n=>c2[n&7], sin=n=>c(n-2), xy=i=>[i>>3,i&7], at=(x,y)=>((x&7)<<3)+(y&7);
const grid=Array.from({length:64},(_,i)=>i), modes=[[3,3],[-1,1]];
const full=[],group=[];
for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++){
 group.push([x,y,BigInt((x===0?4:1)*(y===0?4:1))]);
 for(let z=-1;z<=1;z++){
  const d=x*x+y*y+z*z;
  if(d<3)full.push([x,y,d===0?12n:d===1?2n:1n]);
 }
}
const Zero=[0n,0n], One=[1n,0n], check=(v,s)=>{if(!v)throw Error(s);};
const abs=x=>x<0n?-x:x, mod=(x,p)=>(x%p+p)%p;
const bits=x=>abs(x).toString(2).length;
const val=(x,p)=>{let k=0;if(x===0n)return Infinity;for(;x%p===0n;x/=p)k++;return k;};
const width=(b,p=11n)=>{let m=1n,d=0;while(m<=b){m*=p;d++;}return {m,d};};
const gcd=(x,y)=>{x=abs(x);y=abs(y);while(y)[x,y]=[y,x%y];return x;};
function ring(M){
 const read=x=>M?mod(x,M):x;
 const s=(a,n)=>[read(a[0]*n),read(a[1]*n)];
 const a=(u,v)=>[read(u[0]+v[0]),read(u[1]+v[1])];
 const m=([u,v],[x,y])=>[read(u*x+2n*v*y),read(u*y+v*x)];
 const t=([x,y])=>[x,read(-y)], n=([x,y])=>read(x*x-2n*y*y);
 const sq=x=>m(x,x), sum=xs=>xs.reduce(a,Zero);
 const eq=(x,y)=>x[0]===y[0]&&x[1]===y[1];
 return {read,s,a,m,t,n,sq,sum,eq};
}
function launch(M,st){
 const {s,a,m,sq,sum,eq,read}=ring(M);
 const out=grid.map(()=>[Zero,Zero,Zero]);
 for(const i of grid){
  const [x,y]=xy(i), l=x+2*y, r=2*x+y;
  const R=a([4096n,0n],s(a(c(3*x+3*y),s(c(y-x),9n)),-3n));
  const U=a(s(sin(l),2n),sin(r)), V=a(s(sin(l),-1n),s(sin(r),-2n));
  const E=a(sq(U),sq(V));
  for(const [ex,ey,w] of st){
   const q=a(s(U,BigInt(ex)),s(V,BigInt(ey)));
   const f=s(m(R,a(a([8192n,0n],s(q,384n)),a(s(sq(q),9n),s(E,-3n)))),w);
   const j=at(x+ex,y+ey);
   for(const [k,z] of [1n,BigInt(ex),BigInt(ey)].entries())out[j][k]=a(out[j][k],s(f,z));
  }
 }
 check(eq(sum(out.map(t=>t[0])),[read(64n*D),0n]),"launch mass");
 for(const k of [1,2])check(eq(sum(out.map(t=>t[k])),Zero),"launch momentum");
 return out;
}
const firstNormBound=(4n*D)**2n;
const firstRead=width(firstNormBound);
const firstClasses=launch(firstRead.m,group).map(row=>ring(firstRead.m).n(row[0]).toString());
const nbr=grid.map(i=>group.map(([x,y])=>at((i>>3)-x,(i&7)-y)));
const maxLocal=Math.max(...nbr.map(row=>new Set(row.map(i=>firstClasses[i])).size));
const H=129024n*D**3n*firstNormBound**BigInt(maxLocal-1);
const secondRead=width(2n*H*H);
function products(values,read){
 const prefix=[1n], suffix=Array(values.length+1);suffix[values.length]=1n;
 for(let i=0;i<values.length;i++)prefix.push(read(prefix[i]*values[i]));
 for(let i=values.length-1;i>=0;i--)suffix[i]=read(suffix[i+1]*values[i]);
 return {total:prefix.at(-1), omit:values.map((_,i)=>read(prefix[i]*suffix[i+1]))};
}
function advance(M,st,rows){
 const {s,a,m,t,n,sq,read}=ring(M);
 const norms=rows.map(([R])=>n(R));
 return grid.map(i=>{
  const [x,y]=xy(i), cls=new Map(), indices=[];
  for(const [ex,ey] of st){
   const j=at(x-ex,y-ey), id=firstClasses[j];
   if(!cls.has(id))cls.set(id,{n:norms[j],index:cls.size});
   const g=cls.get(id);
   check(g.n===norms[j],"first norm class");
   indices.push([j,g.index]);
  }
  const p=products(Array.from(cls.values(),z=>z.n),read);
  const out=[Zero,Zero,Zero];
  for(const [k,[ex,ey,w]] of st.entries()){
   const [j,g]=indices[k], [R,U,V]=rows[j];
   const q=a(s(U,BigInt(ex)),s(V,BigInt(ey))), E=a(sq(U),sq(V));
   const bracket=a(s(m(a(R,s(q,3n)),R),2n),a(s(sq(q),9n),s(E,-3n)));
   const f=s(m(bracket,t(R)),read(w*p.omit[g]));
   for(const [k,z] of [1n,BigInt(ex),BigInt(ey)].entries())out[k]=a(out[k],s(f,z));
  }
  return {out,scale:read(72n*D*p.total)};
 });
}
const probe=advance(secondRead.m,group,launch(secondRead.m,group));
const center=(x,p)=>x>p/2n?x-p:x;
const classes=probe.map(({out})=>center(ring(secondRead.m).n(out[0]),secondRead.m).toString());
const exact=ring(null);
function rat(q,d=1n){
 check(d!==0n,"zero denominator");
 const sign=d<0n?-1n:1n;
 const k=gcd(gcd(q[0],q[1]),d)*sign;
 return [q.map(x=>x/k),d/k];
}
const ra=([q,d],[z,e])=>rat(exact.a(exact.s(q,e),exact.s(z,d)),d*e);
const rs=([q,d],n)=>rat(exact.s(q,n),d);
function ratio(q,r){return rat(exact.m(q,exact.t(r)),exact.n(r));}
const isZero=([q])=>q[0]===0n&&q[1]===0n;

const normRows=classes.map(BigInt);
const phases=modes.map(([qx,qy])=>grid.map(i=>{const [x,y]=xy(i);return c(qx*x+qy*y);}));
const sr=ring(secondRead.m);
const specs=modes.map(([qx,qy],k)=>{
 const active=grid.filter(i=>{
  const [R,U,V]=probe[i].out;
  const Q=sr.a(sr.s(U,BigInt(qx)),sr.s(V,BigInt(qy)));
  check(secondRead.m>2n*BigInt(Math.abs(qx)+Math.abs(qy))*H,"zero check window");
  return !sr.eq(phases[k][i],Zero)&&!sr.eq(Q,Zero);
 });
 const L=active.reduce((l,i)=>l/gcd(l,normRows[i])*normRows[i],1n);
 const coeffs=active.map(i=>(L/normRows[i])**2n);
 const height=2n*(BigInt(Math.abs(qx)+Math.abs(qy))*H*H)**2n*coeffs.reduce((a,b)=>a+b,0n);
 const cap=width(2n*height);
 return {active,L,coeffs,cap,height};
});
function readOne(M,stencil,k,flip=false){
 const {s,a,m,t,n,sq,sum,read}=ring(M);
 const [qx,qy]=modes[k], {active,coeffs}=specs[k];
 const rows=advance(M,stencil,launch(M,stencil));
 check(rows.every(({out:[R]},i)=>n(R)===read(normRows[i])),"holdout norm");
 return sum(active.map((i,j)=>{
  const [R,U,V]=rows[i].out,q=a(s(U,BigInt(qx)),s(V,BigInt(qy)));
  return s(m(phases[k][i],sq(m(q,t(R)))),flip?-coeffs[j]:coeffs[j]);
 }));
}
const prime=[17n,19n,23n,29n,31n,37n,41n,43n,47n,53n,59n,61n,67n,71n,73n,79n,83n,89n,97n,101n,103n,107n,109n,113n,127n,257n,65537n].find(p=>specs.every(x=>x.L%p!==0n));
check(Boolean(prime),"holdout choice");
const modulus=prime**3n;
const stats=specs.map(({cap,active,L,height},k)=>{
 const a=readOne(cap.m,group,k).map(x=>center(x,cap.m));
 const hold=readOne(modulus,full,k), bad=readOne(modulus,full,k,true);
 check(a.every(x=>abs(x)<=height),"height");
 check(hold.some(x=>x!==0n)&&hold.every((x,i)=>x===mod(a[i],modulus)),"holdout");
 check(bad.some((x,i)=>x!==hold[i]),"phase sign holdout");
 check(mod(a[0]+cap.m,modulus)!==hold[0],"width fault");
 const [u,d]=rat(exact.s(a,-1n),L*L*64n*(k===0?18n:2n));
 return {digits:cap.d,active:active.length,usedNorms:new Set(active.map(i=>classes[i])).size,
  cofactorBits:bits(L),rawBits:a.map(bits),hold:hold.map(String),prime:String(prime),
  liveRead:{coefficients:u.map(String),denominator:String(d)}};
});
const first=launch(null,full);
const ref=grid.map(()=>[rat(Zero),rat(Zero),rat(Zero)]);
const poleIndices=[];const firstPoleVals=[];let mostNegative=0;
function above0([a,b]){
 if(a>=0n&&b>=0n)return a!==0n||b!==0n;
 if(a<=0n&&b<=0n)return false;
 return a>0n?a*a>2n*b*b:2n*b*b>a*a;
}
for(const [i,[R,U,V]] of first.entries()){
 const [x,y]=xy(i), E=exact.a(exact.sq(U),exact.sq(V));
 const n=exact.n(R);
 check(n>0n&&above0(R),"positive rho first");
 const rowVal=Math.min(...R.map(k=>val(k,11n)));
 if(rowVal>0){poleIndices.push(i);firstPoleVals.push(rowVal);}
 for(const [ex,ey,w] of full){
  const q=exact.a(exact.s(U,BigInt(ex)),exact.s(V,BigInt(ey)));
  const stress=exact.a(exact.s(exact.sq(q),9n),exact.s(E,-3n));
  const f=rs(ra(rat(exact.s(exact.a(R,exact.s(q,3n)),2n)),ratio(stress,R)),w);
  const G=rat(f[0],f[1]*72n*D);
  mostNegative=Math.min(mostNegative,Math.min(...G[0].map(k=>val(k,11n)))-val(G[1],11n));
  check(above0(G[0])&&above0(exact.t(G[0])),"positive populations both embeddings");
  const j=at(x+ex,y+ey);
  for(const [k,z] of [1n,BigInt(ex),BigInt(ey)].entries())ref[j][k]=ra(ref[j][k],rs(G,z));
 }
}
for(let k=0;k<3;k++){
 let z=ref.reduce((a,row)=>ra(a,row[k]),rat(Zero));
 check(isZero(ra(z,rat([k===0?-64n:0n,0n]))),"exact conservation referee");
}
const rawRef=modes.map(([qx,qy])=>ref.reduce((agg,[R,U,V],i)=>{
 const q=ra(rs(U,BigInt(qx)),rs(V,BigInt(qy)));
 const u=ratio(exact.s(q[0],R[1]),exact.s(R[0],q[1]));
 const [x,y]=xy(i);
 return ra(agg,rat(exact.m(exact.sq(u[0]),c(qx*x+qy*y)),u[1]**2n));
},rat(Zero)));

for(const [i,[u,d]] of rawRef.entries()){
 const chosen=stats[i].liveRead;
 const fullPressure=rat(exact.s(u,-1n),d*64n*(i===0?18n:2n));
 check(fullPressure[1]===BigInt(chosen.denominator)&&fullPressure[0].every((x,j)=>x===BigInt(chosen.coefficients[j])),"independent full-population target");
}
const fullFields=advance(null,group,first);
check(fullFields.every(({out,scale},i)=>out.every((x,j)=>isZero(ra(rat(x,scale),rs(ref[i][j],-1n))))),"independent 192 field controls");
const outputVals=ref.map(([R])=>Math.min(...R[0].map(x=>val(x,11n)))-val(R[1],11n));
const densityHistogram=Object.fromEntries([-1,0,1,2].map(x=>[x,outputVals.filter(y=>x===y).length]));
check(poleIndices.length===4&&firstPoleVals.every(x=>x===1)&&mostNegative===-1,"pole depths and signed outgoing scale");
check(densityHistogram[-1]===21&&densityHistogram[0]===43,"late signed density depths");
const result={firstNormDigits:firstRead.d, lateNormDigits:secondRead.d, mostNegative, poleIndices, densityHistogram, pressure:stats};
console.log(JSON.stringify(result));
