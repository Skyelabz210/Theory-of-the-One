
"use strict";
const assert=(x,msg)=>{if(!x)throw Error(msg)}, B=BigInt;
const sum=a=>a.reduce((x,y)=>x+y,0n), mod=(x,p)=>(x%p+p)%p;
function gcd(x,y){while(y)[x,y]=[y,x%y];return x<0n?-x:x}
function inv(x,p){
 let [a,b,c,d]=[p,mod(x,p),0n,1n];
 while(b){const q=a/b;[a,b,c,d]=[b,a-q*b,d,c-q*d]}
 assert(a===1n,"not a unit");return mod(c,p)
}
const vec=[[0,0,0]];
for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++)for(let z=-1;z<=1;z++)
 if([1,2].includes(x*x+y*y+z*z))vec.push([x,y,z]);
const w=vec.map(v=>[12n,2n,1n][v.reduce((s,x)=>s+x*x,0)]), v=vec.map(c=>c.map(B));
const s6=[2n,3n,5n,7n,11n,13n], s=[17n,19n,23n,29n,31n,37n,65537n,1000000007n,1000000009n], lanes=[...s6,...s];
const cells=27,D0=144n, ix=(x,y,z)=>((x+3)%3)*9+((y+3)%3)*3+((z+3)%3);
const dest=Array.from({length:cells},(_,j)=>vec.map(([x,y,z])=>ix(((j/9)|0)+x,((j/3)|0)%3+y,j%3+z)));
const stream=a=>{const b=a.map(()=>[]);for(let j=0;j<cells;j++)for(let i=0;i<19;i++)b[dest[j][i]][i]=a[j][i];return b};
const dot=(a,b)=>sum(a.map((x,i)=>x*b[i]));
const moments=a=>[sum(a), ...[0,1,2].map(k=>sum(a.map((x,i)=>x*v[i][k])))];
const init=Array.from({length:cells},(_,j)=>w.map((k,i)=>6n*k+B((j*73+i*97+j*i*19)%13-6)));
assert(init.flat().every(x=>x>=0n) && new Set(init.map(a=>sum(a))).size>1,"source fixture");
const seed=(a,p)=>a.map(x=>x.map(y=>mod(y,p)));
function prefix(r,p){const a=[1n];for(const x of r)a.push(a.at(-1)*x%p);return a}
function numerator([R,...J],i){const q=dot(v[i],J);return 2n*R*R+6n*R*q+9n*q*q-3n*dot(J,J)}
function homogeneous({F,D},p){
 const m=F.map(moments), pre=prefix(m.map(x=>x[0]),p), L=pre.at(-1), G=[];
 let post=1n;
 for(let j=cells-1;j>=0;j--){
  const H=pre[j]*post%p;G[j]=F[j].map((f,i)=>mod(72n*L*f+w[i]*H*numerator(m[j],i),p));
  post=post*m[j][0]%p;
 }
 return {F:stream(G),D:144n*L*D%p};
}
function normalized(F,p){
 const m=F.map(moments), r=m.map(x=>mod(x[0],p)), pre=prefix(r,p);
 if(gcd(pre.at(-1),p)!==1n)return null;
 const d=inv(144n,p), G=[];let post=inv(pre.at(-1),p);
 for(let j=cells-1;j>=0;j--){
  const ri=pre[j]*post%p;
  assert(ri*r[j]%p===1n,"batch inversion");
  G[j]=F[j].map((f,i)=>mod(d*(72n*f+w[i]*ri*numerator(m[j],i)),p));
  post=post*r[j]%p;
 }
 return stream(G);
}
// Verification-only scalar oracle, using a distinct primitive: exact integer division.
function scalar({F,D}){
 const m=F.map(moments), L=m.reduce((p,[R])=>p*R,1n), d=144n*L*D;
 assert(L>0n,"positive density scale");
 const G=F.map((a,j)=>{
  const [R,...J]=m[j];assert(R>0n && L%R===0n,"valid exact quotient");
  const H=L/R, norm=dot(J,J);
  const E=a.map((_,i)=>{
   const s=dot(J,v[i]);return w[i]*H*(2n*R*R+6n*R*s+9n*s*s-3n*norm)
  });
  const b=a.map((f,i)=>72n*L*f+E[i]);
  assert(moments(b).every((x,k)=>x===144n*L*m[j][k]),"local mass or momentum");
  assert(b.every((f,i)=>f>=0n && f-E[i]===72n*L*a[i]),"positivity or inverse");
  return b;
 });
 return {F:stream(G),D:d};
}
function directSeed(a,p,D){const d=inv(D,p);return a.map(x=>x.map(y=>mod(y*d,p)))}
// Independent rational equation on sampled cells; cross-multiply once, never form
// unreduced chains of rational fixtures. Formula uses U=J/R rather than F'.
function sample(before,after,step){
 const j=[0,7,23][step-1], a=before.F[j], [R,...J]=moments(a), norm=dot(J,J);
 const Q=R*R;
 for(let i=0;i<19;i++){
  const s=dot(v[i],J);
  const eqPoly=2n*Q+6n*R*s+9n*s*s-3n*norm;
  const A=72n*Q*a[i]+w[i]*R*eqPoly, den=144n*Q*before.D;
  assert(A*after.D===den*after.F[dest[j][i]][i],"local rational equation");
 }
 return 19;
}
// One bounded rational query, from pure unit-sister results, at the boundary.
function readRational(reads,U,V){
 const P=reads.reduce((a,[p])=>a*p,1n);
 if(P<=2n*U*V) return null;
 const x=mod(sum(reads.map(([p,r])=>{const k=P/p;return r*k*inv(k,p)})),P);
 let [r,z,t,u]=[P,x,0n,1n];
 while(z>U){const q=r/z;[r,z,t,u]=[z,r-q*z,u,t-q*u]}
 if(u<0n){z=-z;u=-u}
 const g=gcd(z,u);
 if(u>0n){z/=g;u/=g}
 assert(u>0n&&u<=V&&z>=-U&&z<=U&&mod(z-u*x,P)===0n,"rational reconstruction");
 return [z,u];
}
function run(laneOnly){
 let q={F:init,D:D0}, M0=moments(init[0]).map((_,k)=>sum(init.map(a=>moments(a)[k])));
 let h=lanes.map(p=>({F:seed(init,p),D:D0%p})), f=s.map(p=>directSeed(init,p,D0));
 const steps=[];let H=0,U=0,R=0,query;
 for(let t=1;t<=3;t++){
  const next=h.map((a,i)=>homogeneous(a,lanes[i]));
  f=f.map((a,i)=>a===null?null:normalized(a,s[i]));
  if(!laneOnly){
   const prev=q;q=scalar(q);R+=sample(prev,q,t);
   const post=M0.map((_,k)=>sum(q.F.map(a=>moments(a)[k])));
   assert(post.every((x,k)=>x*D0===M0[k]*q.D),"global conservation");
   for(const [i,p] of lanes.entries()){
    const a=next[i];assert(a.D===q.D%p,"denominator mismatch");H++;
    for(let j=0;j<cells;j++)for(let k=0;k<19;k++){
     assert(a.F[j][k]===q.F[j][k]%p,"numerator mismatch");H++;
    }
   }
   for(const [i,p] of s.entries())if(f[i]){
    const e=directSeed(q.F,p,q.D);
    for(let j=0;j<cells;j++)for(let k=0;k<19;k++){
     assert(f[i][j][k]===e[j][k],"normalized sister mismatch");U++;
    }
   }
  }
  if(t===1){
   const j=3,k=0, lim=330n, un=780n*lim*lim, ud=144n*D0*lim;
   const readings=s.flatMap((p,i)=>f[i]?[[p,f[i][j][k]]]:[]);
   query=readRational(readings,un,ud);
   assert(query!==null && readRational(readings.slice(0,1),un,ud)===null,"capacity window gate");
   if(!laneOnly)assert(query[0]*q.D===query[1]*q.F[j][k],"independent exact readout");
  }
  h=next;
  steps.push({step:t,vanishedPrimary:s6.filter((_,i)=>h[i].D===0n&&h[i].F.flat().every(x=>x===0n)).map(String),wideScaleBits:laneOnly?null:q.D.toString(2).length,liveSisters:s.filter((_,i)=>f[i]).map(String)});
 }
 assert(f[s.indexOf(65537n)]!==null,"65537 must survive fixture");
 const p=17n, bad=init.map(x=>x.slice());bad[0]=[17n,...Array(18).fill(0n)];
 assert(normalized(directSeed(bad,p,D0),p)===null,"nonunit refusal");
 assert(homogeneous({F:seed(bad,p),D:D0%p},p).D===0n,"authentic homogeneous scale");
 const P=2n**48n, lift=homogeneous({F:seed(init,P),D:D0%P},P);
 let e=0n,x=lift.D;assert(x!==0n,"valuation outside capacity");
 while((x&1n)===0n){e++;x>>=1n}
 const factor=1n<<e;
 const j=lift.F.findIndex(a=>a.some(n=>n%factor===0n&&((n/factor)&1n)===1n));
 assert(j>=0,"need independent bit witness");
 const i=lift.F[j].findIndex(n=>n%factor===0n&&((n/factor)&1n)===1n);
 assert(e>0n&&e<48n&&lift.F[j][i]%2n===0n&&lift.D%2n===0n,"primary alias");
 if(!laneOnly){const w1=scalar({F:init,D:D0});const n=w1.F[j][i];assert(n%factor===0n&&((n/factor)&1n)===1n&&((w1.D/factor)&1n)===1n,"bit oracle");}
 return {laneOnly,grid:"3x3x3",homogeneousChecks:H,normalizedChecks:U,rationalEquationChecks:R,steps,nonunit17:"refused",sharedFactorRead:{cell:j,velocity:vec[i],removedTwos:String(e),primaryPair:[0,0],exactReducedBit:1},exactRationalRead:{cell:3,velocity:vec[0],value:query.map(String),insufficientSister:"refused"}};
}

console.log(JSON.stringify(run(process.argv.includes("--lane-only")),null,2));
