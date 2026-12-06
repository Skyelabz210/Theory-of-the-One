const receipt=(()=>{
const S=1n<<192n;
const floor=(a,b)=>{const q=a/b;return a<0n&&a%b!==0n?q-1n:q;};
const ceil=(a,b)=>-floor(-a,b);
const rat=(a,b=1n)=>[floor(a*S,b),ceil(a*S,b)];
const add=([a,b],[c,d])=>[a+c,b+d];
const neg=([a,b])=>[-b,-a];

const sq=([a,b])=>{const x=a*a,y=b*b;return [a<=0n&&b>=0n?0n:floor(x<y?x:y,S),ceil(x>y?x:y,S)];};
const times=([a,b],n,d=1n)=>n<0n?times([-b,-a],-n,d):[floor(n*a,d),ceil(n*b,d)];
const div=([a,b],[c,d])=>{if(c<=0n)throw Error('density'); const low=floor(a*S,a>=0n?d:c),hi=ceil(b*S,b>=0n?c:d);return [low,hi];};
const lattice=[];
for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++)for(let z=-1;z<=1;z++){
 const n=x*x+y*y+z*z;if(n<3)lattice.push([x,BigInt(x),BigInt(y),n===0?12n:n===1?2n:1n]);
}
const zero=()=>[0n,0n];
const coeff=(i,N)=>{
 const u=BigInt(i>N/2?i-N:i),n=BigInt(N);
 return [[10001n*n-4n*(u<0n?-u:u),n],[0n,1n],[u*(n*n-4n*u*u)**2n,n**5n]];
};
const p=11n, mod=(x,m)=>((x%m)+m)%m, power=w=>p**BigInt(w);
const inv=(x,m)=>{x=mod(x,m);let a=x,b=m,u=1n,v=0n;while(b){const q=a/b;[a,b]=[b,a-q*b];[u,v]=[v,u-q*v];}if(a!==1n)throw Error('nonunit');return mod(u,m);};
const val=(x,w)=>{if(x===0n)return w;let q=0;while(q<w&&x%p===0n){q++;x/=p;}return q;};
function envelope(x,N){
 const u=(i)=>div(x[i][2],x[i][0]);
 return [times(add(x[0][0],neg(x[N/4][0])),1n,3n),times(add(u(1),neg(u(N-1))),BigInt(N),2n)];
}
function observe(x,N,w){
 const ds=[1,N-1].map(i=>val(x[i][0],w)),F=Math.max(...ds),m=power(w),u=(i,d)=>mod(power(F-d)*x[i][2]*inv(x[i][0]/power(d),m),m);
 return {pressure:String(mod((x[0][0]-x[N/4][0])*inv(3n,m),m)),shear:String(mod(BigInt(N)*(u(1,ds[0])-u(N-1,ds[1]))*inv(2n,m),m)),shearScale:F};
}

const make=(n,f)=>Array.from({length:n},(_,i)=>f(i));
const ids=[-1,0,1];
const realFields=f=>lattice.reduce(([r,j,k],[,x,y],i)=>[add(r,f[i]),add(j,times(f[i],x)),add(k,times(f[i],y))],[zero(),zero(),zero()]);
function reEq([r,j,k]){
 const norm=add(sq(j),sq(k));
 return lattice.map(([,x,y,w])=>{
  const dot=add(times(j,x),times(k,y));
  return times(add(add(r,times(dot,3n)),div(add(times(sq(dot),9n),times(norm,-3n)),times(r,2n))),w,36n);
 });
}
function realStep(f,N,q){
 const g=make(N,()=>[]);
 for(let i=0;i<N;i++){
  const eq=reEq(realFields(f[i]));
  lattice.forEach(([dx],j)=>{
   const v=add(times(f[i][j],q-2n,q),times(eq[j],2n,q));
   if(v[0]<=0n)throw Error("population positivity");
   g[(i+dx+N)%N][j]=v;
  });
 }
 return g;
}
const groupFields=xs=>[xs[0]+xs[1]+xs[2],xs[2]-xs[0],xs[3]+xs[4]+xs[5]];
const fullFields=xs=>lattice.reduce(([r,j,k],[,x,y],i)=>[r+xs[i],j+x*xs[i],k+y*xs[i]],[0n,0n,0n]);
function prepare(fields,w,e,full){
 const v=fields.map(z=>z.map(x=>val(x,w)));
 if(v.some(z=>z[0]>=w))throw Error("density valuation");
 const B=Math.max(0,...v.flatMap(([d,j,k])=>full?[d-2*j,d-2*k]:[d-2*j,d-j-k]));
 const L=Math.max(0,...v.flatMap(([d,j,k])=>full?[d-B,2*d-B-2*j,2*d-B-2*k]:[d-B,2*d-B-2*j,2*d-B-j-k]));
 if(w-L<=18)throw Error("precision refusal "+w+" "+L);
 w-=L; const m=power(w), F=power(B);
 const ctx={w,e:e+B,m,F,h:inv(2n,m),sixth:inv(6n,m),t:inv(3n,m),i72:inv(72n,m)};
 return [ctx,v.map(z=>power(z[0]))];
}
function groupEq([r,j,k],D,{m,F,h,sixth,t}){
 const rec=inv(r/D,m);
 if(F*j*j%D!==0n||F*j*k%D!==0n)throw Error("group divisibility");
 const g=F*j*j/D*h*rec, u=F*j*k/D*h*rec;
 return [F*(r*sixth-j*h)+g,F*2n*r*t-2n*g,F*(r*sixth+j*h)+g,
 F*k*sixth-u,F*2n*k*t,F*k*sixth+u].map(z=>mod(z,m));
}
function fullEq([r,j,k],D,{m,F,i72}){
 const rec=inv(r/D,m), norm=j*j+k*k;
 return lattice.map(([,x,y,a])=>{
  const z=x*j+y*k,Q=F*(9n*z*z-3n*norm);
  if(Q%D!==0n)throw Error("full divisibility");
  return mod(a*(2n*F*(r+3n*z)+Q/D*rec)*i72,m);
 });
}
function modStep(xs,N,q,old,full){
 const field=full?fullFields:groupFields, eq=full?fullEq:groupEq;
 const prev=power(old.w);
 const moments=xs.map(x=>field(x).map(z=>mod(z,prev)));
 const [ctx,ds]=prepare(moments,old.w,old.e,full), {m,F}=ctx;
 const W=2n*inv(q,m), C=1n-W, g=make(N,()=>[]);
 xs.forEach((x,i)=>{
  eq(moments[i],ds[i],ctx).forEach((v,j)=>{
   const dx=full?lattice[j][0]:ids[j%3], dest=(i+dx+N)%N;
   g[dest][j]=mod(C*F*x[j]+W*v,m);
  });
 });
 return [g,ctx];
}
function starts(N,cap,full){
 const m=power(cap), state=make(N,i=>coeff(i,N).map(([a,b])=>mod(a*inv(b,m),m)));
 const [ctx,ds]=prepare(state,cap,0,full), f=full?fullEq:groupEq;
 return [state.map((y,i)=>f(y,ds[i],ctx)),ctx];
}
function project(x,m){
 const g=Array(6).fill(0n);
 x.forEach((z,j)=>{const [d,,cy]=lattice[j];g[d+1]+=z;g[d+4]+=cy*z;});
 return g.map(v=>mod(v,m));
}
function score(xs,ref,prod){
 const m=power(12+Math.abs(prod.e-ref.e));
 if(Math.min(prod.w,ref.w)<12+Math.abs(prod.e-ref.e))throw Error('insufficient independent comparison width');
 const Sc=power(Math.max(0,prod.e-ref.e)), Sr=power(Math.max(0,ref.e-prod.e));
 let match=0;
 xs.forEach((xs,i)=>{
  const f=project(ref.x[i],m);
  xs.forEach((v,j)=>{
   if(mod(v*Sr-f[j]*Sc,m)!==0n)throw Error("mod comparison");
   match++;
  });
 });
 return match;
}
function run(N){
 const q=BigInt(N/8+1);
 let real=make(N,i=>reEq(coeff(i,N).map(z=>rat(...z))));
 let [lane,P]=starts(N,120,false),[full,F]=starts(N,220,true);
 let scores=0,obs=[];
 for(let t=1;t<=N/2;t++){
  real=realStep(real,N,q);
  [lane,P]=modStep(lane,N,q,P,false);
  [full,F]=modStep(full,N,q,F,true);
  scores+=score(lane,{...F,x:full},P);
  const totals=lane.map(groupFields).reduce((a,x)=>a.map((v,j)=>v+x[j]),[0n,0n,0n]);
  if(totals.some((z,k)=>mod(z-(k===0?10000n*BigInt(N)*power(P.e):0n),P.m)!==0n))throw Error("exact lane balance");
  if(t===N/4||t===N/2){
   const fields=lane.map(groupFields).map(x=>x.map(z=>mod(z,P.m)));
   const required=Math.max(...[1,N-1].map(i=>val(fields[i][0],P.w)));
   if(P.w<8+required)throw Error("shear width");
   const ys=envelope(real.map(realFields),N), yz=observe(fields,N,8);
   obs.push({t,bounds:ys.map(a=>a.map(String)),width:P.w,scale:P.e,modular:yz});
  }
 }
 return {N,omega:"2/"+q,scores,obs};
}

const data=[8,16,32,64].map(run);
const lessThan=(n,d,q)=>n*d<q*S;
for(const r of data) for(const o of r.obs)for(const b of o.bounds){
 const [lo,hi]=b.map(BigInt); if(!lessThan(hi-lo,10n**52n,1n))throw Error("real interval");
}
for(let t=0;t<2;t++)for(let j=0;j<2;j++){
 const [a,b]=data[2].obs[t].bounds[j].map(BigInt),[c,d]=data[3].obs[t].bounds[j].map(BigInt);
 const num=j===0?2n:74n, den=j===0?10n**4n:10n**8n;
 if(!lessThan(d-a,den,num)||!lessThan(b-c,den,num))throw Error("mesh gap");
}
const memoryControls=[];
for(const q of [2n,3n,5n,9n]){
 const N=8,pop=Array(19).fill(0).map((_,i)=>lattice[i][3]);
 const indices=(x,y)=>{const k=lattice.findIndex(([a,,b],i)=>a===x&&b===BigInt(y)&&(x!==0||lattice[i][3]===2n));if(k<0)throw Error("lift");return k;};
 // The ±x, y=0 channel with weight 2 is the axial one, not a face diagonal.
 const axial=x=>lattice.findIndex(([a,,b,w])=>a===x&&b===0n&&w===(x===0?12n:2n));
 for(let witness=0;witness<3;witness++){
  const f=Array.from({length:N},()=>pop.map(v=>rat(10000n*v,36n)));
  const pert=f.map(xs=>xs.slice());const put=(j,delta)=>{pert[0][j]=add(pert[0][j],rat(BigInt(delta)));};
  if(witness===0){put(axial(-1),1);put(axial(0),-2);put(axial(1),1);}
  else {const s=witness===1?-1:1;put(indices(s,1),1);put(indices(s,-1),-1);put(indices(0,1),-1);put(indices(0,-1),1);}
  const inputA=realFields(f[0]),inputB=realFields(pert[0]);
  if(inputA.some((v,i)=>v.some((z,j)=>z!==inputB[i][j])))throw Error("input differs");
  const fa=realStep(f,N,q).map(realFields),fb=realStep(pert,N,q).map(realFields);
  const dest=witness===2?1:N-1, field=witness===0?0:2, n=BigInt(witness===0?1:2)*(q-2n);
  const target=rat(n,q), a=fa[dest][field],b=fb[dest][field],lo=b[0]-a[1],hi=b[1]-a[0];
  if(target[0]<lo || target[1]>hi || (q>2n&&lo<=0n))throw Error("memory separation");
  memoryControls.push({q:String(q),witness,targetNR:String(n)});
 }
}
return {data,memoryControls};
})();
console.log(JSON.stringify(receipt,null,2));
