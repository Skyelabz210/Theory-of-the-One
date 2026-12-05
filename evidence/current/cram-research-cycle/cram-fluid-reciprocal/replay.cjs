
"use strict";
const mod=(x,p)=>(x%p+p)%p, ab=x=>x<0n?-x:x;
const sum=a=>a.reduce((a,b)=>a+b,0n);
function assert(x,s){if(!x)throw Error(s)}
function inv(a,m){let [r,s,u,v]=[m,mod(a,m),0n,1n];while(s){const q=r/s;[r,s,u,v]=[s,r-q*s,v,u-q*v]}assert(r===1n,"nonunit");return mod(u,m)}
const floor=(x,p)=>(x-mod(x,p))/p;
const R0=10000n;
function poly(d,m,p=0n){
 const red=x=>p?mod(x,p):x;
 let x=1n,y=1n;
 for(let k=0;k<m;k++){y=red(R0*y);x=red(y-d*x)}
 return x;
}
function panel(){
 let result=[],checks=0;
 for(const delta of [100n,500n])for(const m of [1,2,3]){
  const D=R0**BigInt(m+1), transport=[3n,7n,11n,13n,17n];
  const u=transport.map(p=>inv(D,p));
  let matches=0,maxErr=[0n,1n];
  for(let i=-10n;i<=10n;i++)for(let j=-1000n;j<=1000n;j+=50n){
   const d=i*delta/10n,r=R0+d,P=poly(d,m),cur=j*j*P+D/2n;
   assert(r*P===D-(-d)**BigInt(m+1),"geometric identity");
   const spare=mod(cur,D), exact=floor(cur,D);
   for(const [k,p] of transport.entries()){
    const lane=mod(j*j*poly(d,m,p)+D/2n,p);
    assert(mod((lane-spare)*u[k],p)===mod(exact,p),"rounded quotient");
    checks++;
   }
   if(exact===floor(2n*j*j+r,2n*r))matches++;
   const err=ab(exact*r-j*j);
   if(err*maxErr[1]>maxErr[0]*r)maxErr=[err,r];
   const e=BigInt(m+1), C=1000000n*delta**e, Q=(R0-delta)*R0**e;
   assert(2n*err*Q<=r*(Q+2n*C),"certificate");
  }
  result.push({densityBound:String(delta),degree:m,matches,states:861,maxRealError:maxErr.map(String)});
 }
 const d=50n,j=50n,D=R0**3n,N=j*j*poly(d,2)+D/2n;
 const witness={rho:String(R0+d),j:String(j),rounded:String(floor(N,D)),naiveMod17:String(mod(N*inv(D,17n),17n)),repairedMod17:String(mod((N-mod(N,D))*inv(D,17n),17n))};
 assert(witness.naiveMod17!==witness.repairedMod17,"need actual naive counterexample");
 return {checks,result,witness};
}
const N=64,T=256,m=2,D=R0**3n,G=12n*D;
const ps=[7n,11n,13n,17n,19n,23n,29n];
const triangle=i=>i<16?i:i<48?32-i:i-64;
const init=Array.from({length:N},(_,i)=>{
 const r=R0+6n*BigInt(triangle(i)), j=20n*BigInt(triangle((i+9)%N)), B0=2n*floor(r,6n);
 return [(B0-j)/2n,r-B0,(B0+j)/2n];
});
function numer([a,b,c],p=0n){
 const R=a+b+c,J=c-a,S=a+c;
 const z=(R-3n*S)*D+3n*J*J*poly(R-R0,m,p)+G/2n;
 return p?mod(z,p):z;
}
function evolve(a,ks,p=0n){
 const f=(x)=>p?mod(x,p):x;
 return a.map(([l,b,r],i)=>[
   f(a[(i+1)%N][0]+ks[(i+1)%N]),f(b-2n*ks[i]),
   f(a[(i+N-1)%N][2]+ks[(i+N-1)%N])]);
}
function exactK([l,b,r]){
 const rho=l+b+r,j=r-l,S=l+r, d=12n*rho;
 return floor((rho-3n*S)*rho+3n*j*j+d/2n,d);
}
function crt(reads,M){
 const basis=reads.map(([p])=>M/p*inv(M/p,p));
 return a=>mod(sum(a.map((x,i)=>x*basis[i])),M);
}
function run(laneOnly){
 let cap=G**BigInt(T+1), park=init.map(a=>a.slice());
 let lanes=ps.map(p=>init.map(a=>a.map(x=>x%p))), ref=init, truth=init;
 const inverse=ps.map(p=>inv(G,p)), mass=sum(init.flat()), momentum=sum(init.map(a=>a[2]-a[0]));
 let bound=0n,jBound=0n,compares=0,roundingSeams=0,trajectorySeams=0;
 // Every step consumes one digit in the predeclared parking modulus G^(T+1).
 // F^k precision is not regenerated and the physical numerator is never materialized.
 for(let t=0;t<T;t++){
  const pending=park.map(a=>numer(a,cap)), residues=pending.map(x=>x%G), smaller=cap/G;
  const kpark=pending.map(x=>x/G); // exact fixed-radix digit shift on the parking register
  park=evolve(park,kpark,smaller);cap=smaller;
  lanes=lanes.map((a,k)=>{
   const p=ps[k], ks=a.map((x,i)=>mod((numer(x,p)-residues[i])*inverse[k],p));
   return evolve(a,ks,p);
  });
  if(!laneOnly){
   const k0=ref.map(a=>floor(numer(a),G));
   for(let i=0;i<N;i++){
    const rho=sum(ref[i]),j=ref[i][2]-ref[i][0];
    if(ab(rho-R0)>bound)bound=ab(rho-R0);
    if(ab(j)>jBound)jBound=ab(j);
    const ideal=exactK(ref[i]); if(k0[i]!==ideal)roundingSeams++;
    const delta=rho-R0;
    const errorNum=ab(k0[i]*12n*rho-((rho-3n*(ref[i][0]+ref[i][2]))*rho+3n*j*j));
    assert(errorNum*D<=6n*rho*D+3n*j*j*ab(delta)**3n,"observed local error bound");
   }
   ref=evolve(ref,k0);truth=evolve(truth,truth.map(exactK));
   assert(ref.flat().every(x=>x>=0n)&&truth.flat().every(x=>x>=0n),"negative population");
   assert(sum(ref.flat())===mass&&sum(ref.map(a=>a[2]-a[0]))===momentum,"global invariant");
   for(let k=0;k<ps.length;k++)for(let i=0;i<N;i++)for(let j=0;j<3;j++){
    assert(lanes[k][i][j]===mod(ref[i][j],ps[k]),"field vs scalar polynomial");compares++;
   }
   if(ref.some((a,i)=>a.some((x,k)=>x!==truth[i][k])))trajectorySeams++;
  }
 }
 const core=ps.map((p,i)=>[p,i]).filter(([p])=>p!==17n), M=core.reduce((a,[p])=>a*p,1n), merge=crt(core,M);
 assert(M>mass && cap===G,"readout width or parking horizon");
 const out=init.map((a,i)=>a.map((_,j)=>merge(core.map(([,k])=>lanes[k][i][j]))));
 assert(sum(out.flat())===mass&&sum(out.map(a=>a[2]-a[0]))===momentum,"endpoint conservation");
 for(let i=0;i<N;i++)for(let j=0;j<3;j++){
  assert(out[i][j]%17n===lanes[ps.indexOf(17n)][i][j],"independent mod-17 endpoint");
  assert(out[i][j]%G===park[i][j],"independent parking endpoint");
  if(!laneOnly)assert(out[i][j]===ref[i][j],"endpoint exact against polynomial oracle");
 }
 return {laneOnly,steps:T,cells:N,collisions:N*T,endpoints:3*N,mass:String(mass),momentum:String(momentum),degree:m,initialParkingBits:(G**BigInt(T+1)).toString(2).length,compares,roundingSeams,trajectorySeams,measuredMaxDensityOffset:laneOnly?null:String(bound),measuredMaxMomentum:laneOnly?null:String(jBound),maxEndpointErrorVsExact:laneOnly?null:String(out.flat().reduce((a,x,i)=>{const z=ab(x-truth[(i/3)|0][i%3]);return z>a?z:a},0n)),endpoint:out.map(a=>a.map(String))};
}

function rebase(){
 const core=ps.map((p,i)=>[p,i]).filter(([p])=>p!==17n), chk=ps.indexOf(17n), M=core.reduce((a,[p])=>a*p,1n), lift=crt(core,M);
 assert(M>2n*640000n,"insufficient signed moment capacity");
 const center=x=>x>M/2n?x-M:x;
 let fields=ps.map(p=>init.map(a=>a.map(x=>x%p)));
 const inverse=ps.map(p=>inv(G,p));
 const startMass=sum(init.flat()), startMomentum=sum(init.map(a=>a[2]-a[0]));
 let maxD=0n,maxJ=0n;
 for(let t=0;t<T;t++){
  const k=Array.from({length:N},(_,i)=>{
   const a=fields.map(f=>f[i]);
   const rr=a.map(([x,y,z])=>x+y+z), ss=a.map(([x,_,z])=>x+z), jj=a.map(([x,_,z])=>z-x);
   const rd=v=>lift(core.map(([,k])=>v[k]));
   const R=rd(rr), S=rd(ss), J=center(rd(jj));
   assert(mod(R-rr[chk],17n)===0n&&mod(S-ss[chk],17n)===0n&&mod(J-jj[chk],17n)===0n,"independent moment checker");
   assert(ab(R-R0)<=500n&&ab(J)<=1000n&&S<=R&&ab(J)<=S&&mod(S+J,2n)===0n,"public admissibility gate");
   if(ab(R-R0)>maxD)maxD=ab(R-R0);
   if(ab(J)>maxJ)maxJ=ab(J);
   const r=mod(mod((R-3n*S)*D,G)+mod(3n*mod(J*J,G)*poly(R-R0,m,G),G)+G/2n,G);
   const k=a.map((x,h)=>mod((numer(x,ps[h])-r)*inverse[h],ps[h]));
   // Certified |increment|<4096 in this admitted moment window. Check that
   // this collision preserves nonnegative populations for the next rebase.
   const q=center(rd(k));
   assert(mod(q-k[chk],17n)===0n,"independent collision checker");
   assert(ab(q)<4096n && S-ab(J)+2n*q>=0n && R-S-2n*q>=0n,"positive next state");
   return k;
  });
  fields=fields.map((a,i)=>evolve(a,k.map(x=>x[i]),ps[i]));
 }
 const out=init.map((a,i)=>a.map((_,j)=>lift(core.map(([,k])=>fields[k][i][j]))));
 assert(sum(out.flat())===startMass&&sum(out.map(a=>a[2]-a[0]))===startMomentum,"conservation");
 assert(out.every((a,i)=>a.every((x,j)=>x%17n===fields[chk][i][j])),"independent endpoint check");
 return {heldOutChecker:17,combinedTransportPeriod:String(M),parkingBits:G.toString(2).length,maxDensityOffset:String(maxD),maxMomentum:String(maxJ),endpoint:out.map(a=>a.map(String))};
}

const report=process.argv.includes("--lane-only") ? {fixedHorizon:run(true),rebased:rebase()} : {panel:panel(),verification:run(false),fixedHorizon:run(true),rebased:rebase()};
const a=JSON.stringify(report.rebased.endpoint);if(JSON.stringify(report.fixedHorizon.endpoint)!==a||(report.verification&&JSON.stringify(report.verification.endpoint)!==a))throw Error("endpoint mismatch");
console.log(JSON.stringify(report,null,2));
