const results = (() => {
const S=1n<<192n;
const floor=(a,b)=>{const q=a/b;return a<0n&&a%b!==0n?q-1n:q;};
const ceil=(a,b)=>-floor(-a,b);
const rat=(a,b=1n)=>[floor(a*S,b),ceil(a*S,b)];
const add=([a,b],[c,d])=>[a+c,b+d];
const neg=([a,b])=>[-b,-a];
const mul=([a,b],[c,d])=>{const ar=[a*c,a*d,b*c,b*d].sort((x,y)=>x<y?-1:x>y?1:0);return [floor(ar[0],S),ceil(ar[3],S)];};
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
function full(x,N){
 const nxt=Array.from({length:N},()=>[zero(),zero(),zero()]);
 for(let i=0;i<N;i++){
  const [r,j,k]=x[i],sumsq=add(sq(j),sq(k));
  for(const [dx,cx,cy,w] of lattice){
   const dot=add(times(j,cx),times(k,cy));
   const f=times(add(add(r,times(dot,3n)),div(add(times(sq(dot),9n),times(sumsq,-3n)),times(r,2n))),w,36n);
   if(f[0]<=0n)throw Error("population");
   const out=nxt[(i+dx+N)%N];
   out[0]=add(out[0],f);out[1]=add(out[1],times(f,cx));out[2]=add(out[2],times(f,cy));
  }
 }
 return nxt;
}
const p=11n, mod=(x,m)=>((x%m)+m)%m, power=w=>p**BigInt(w);
const inv=(x,m)=>{x=mod(x,m);let a=x,b=m,u=1n,v=0n;while(b){const q=a/b;[a,b]=[b,a-q*b];[u,v]=[v,u-q*v];}if(a!==1n)throw Error('nonunit');return mod(u,m);};
const val=(x,w)=>{if(x===0n)return w;let q=0;while(q<w&&x%p===0n){q++;x/=p;}return q;};
function grouped(x,N,w,e){
 const vals=x.map(a=>a.map(z=>val(z,w)));
 if(vals.some(a=>a[0]>=w))throw Error("unknown density valuation");
 const B=Math.max(0,...vals.flatMap(([d,j,k])=>[d-2*j,d-j-k]));
 const L=Math.max(0,...vals.flatMap(([d,j,k])=>[2*d-j-B,2*d-k-B,d-B]));
 if(w<=L)throw Error("precision");
 w-=L;const m=power(w),F=power(B),b2=inv(2n,m),b3=inv(3n,m),b6=inv(6n,m);
 const nxt=Array.from({length:N},()=>[0n,0n,0n]);
 for(let i=0;i<N;i++){
  const [r,j,k]=x[i],d=power(vals[i][0]);
  const divj=inv(r/d,m);
  if(F*j*j%d!==0n || F*j*k%d!==0n)throw Error("divisibility");
  const g=mod(F*j*j/d*b2*divj,m), h=mod(F*j*k/d*b2*divj,m);
  for(const dx of [-1,0,1]){
   const sign=BigInt(dx),nx=nxt[(i+dx+N)%N];
   const mass=dx===0?F*2n*r*b3-2n*g:F*(r*b6+sign*j*b2)+g;
   const transverse=dx===0?F*2n*k*b3:F*k*b6+sign*h;
   nx[0]=mod(nx[0]+mass,m);nx[1]=mod(nx[1]+sign*mass,m);nx[2]=mod(nx[2]+transverse,m);
  }
 }
 return [nxt,w,e+B,{B,L,maxV:Math.max(...vals.map(z=>z[0]))}];
}
function envelope(x,N){
 const u=(i)=>div(x[i][2],x[i][0]);
 return [times(add(x[0][0],neg(x[N/4][0])),1n,3n),times(add(u(1),neg(u(N-1))),BigInt(N),2n)];
}
function observe(x,N,w){
 const ds=[1,N-1].map(i=>val(x[i][0],w)),F=Math.max(...ds),target=Math.min(8,w-F);if(target<=0)throw Error('velocity digit budget');const m=power(target),u=(i,d)=>mod(power(F-d)*x[i][2]*inv(x[i][0]/power(d),m),m);
 return {pressure:String(mod((x[0][0]-x[N/4][0])*inv(3n,m),m)),shear:String(mod(BigInt(N)*(u(1,ds[0])-u(N-1,ds[1]))*inv(2n,m),m)),shearScale:F,width:target};
}

function modularFull(x,N,w,e){
 const vals=x.map(a=>a.map(z=>val(z,w)));
 if(vals.some(a=>a[0]>=w))throw Error("full density");
 const B=Math.max(0,...vals.map(([d,j,k])=>d-2*Math.min(j,k)));
 const loss=Math.max(0,...vals.map(([d,j,k])=>Math.max(d-B,2*d-B-2*Math.min(j,k))));
 if(w<=loss+12)throw Error("full precision");
 w-=loss;const m=power(w),F=power(B),one72=inv(72n,m);
 const nxt=Array.from({length:N},()=>[0n,0n,0n]);
 for(let i=0;i<N;i++){
  const [r,j,k]=x[i],D=power(vals[i][0]),rec=inv(r/D,m),kk=j*j+k*k;
  for(const [dx,cx,cy,a] of lattice){
   const v=cx*j+cy*k, q=F*(9n*v*v-3n*kk);
   if(q%D!==0n)throw Error("full numerator");
   const pop=mod(a*(2n*F*(r+3n*v)+q/D*rec)*one72,m);
   const dest=nxt[(i+dx+N)%N];
   dest[0]=mod(dest[0]+pop,m);dest[1]=mod(dest[1]+cx*pop,m);dest[2]=mod(dest[2]+cy*pop,m);
  }
 }
 return [nxt,w,e+B];
}


function run(N){
 let xr=Array.from({length:N},(_,i)=>coeff(i,N).map(a=>rat(...a)));
 const cap=168;let w=cap,e=0, m=power(w),xm=Array.from({length:N},(_,i)=>coeff(i,N).map(([a,b])=>mod(a*inv(b,m),m)));
 let history=[],obs=[], rw=460,re=0,rf=Array.from({length:N},(_,i)=>coeff(i,N).map(([a,b])=>mod(a*inv(b,power(rw)),power(rw)))), matches=0;
 for(let t=1;t<=N/2;t++){
  xr=full(xr,N);let report; [xm,w,e,report]=grouped(xm,N,w,e);history.push(report);[rf,rw,re]=modularFull(rf,N,rw,re);
 const delta=re-e, M=power(12+Math.abs(delta));
 if(w+Math.max(delta,0)<12+Math.abs(delta)||rw+Math.max(-delta,0)<12+Math.abs(delta))throw Error("matched comparison precision");
 const checkRing=power(w);
 const sum=(q,k)=>q.reduce((a,v)=>a+v[k],0n);
 for(let k=0;k<3;k++){
  const want=k===0?10000n*BigInt(N)*power(e):0n;
  if(mod(sum(xm,k)-want,checkRing)!==0n)throw Error("grouped exact balance");
  const [lo,hi]=xr.reduce((a,v)=>add(a,v[k]),zero());
  const exact=k===0?10000n*BigInt(N)*S:0n;
  if(exact<lo||exact>hi)throw Error("reference balance enclosure");
 }
 for(let i=0;i<N;i++)for(let j=0;j<3;j++){
  if(mod(xm[i][j]*power(Math.max(re-e,0)) - rf[i][j]*power(Math.max(e-re,0)),M)!==0n)throw Error("modular control "+N+" "+t+" "+i+" "+j);
  matches++;
 }
  if(t===N/4||t===N/2){
    const y=envelope(xr,N), ymod=observe(xm,N,w);
    obs.push({t,w,e,scaledBounds:y.map(a=>a.map(String)), residues:ymod});
  }
 }
 return {N,history,obs,matches,rw,re};
}

const results=[8,16,32,64].map(run);
const check=(condition,message)=>{if(!condition)throw Error(message);};
for(let j=0;j<2;j++){
 const signs=j===0?[1,1]:[-1,1];
 for(const r of results)for(let k=0;k<2;k++){
  const [lo,hi]=r.obs[j].scaledBounds[k].map(BigInt);
  check(signs[k]===1?lo>0n:hi<0n,"observable sign");
  check((hi-lo)*10n**47n<S,"outward width");
 }
 const limits=[[6n,1000n],[628n,100000000n]];
 for(let k=0;k<2;k++){
  const [a,b]=results[2].obs[j].scaledBounds[k].map(BigInt);
  const [c,d]=results[3].obs[j].scaledBounds[k].map(BigInt);
  const [n,m]=limits[k];
  check((d-a)*m<n*S&&(b-c)*m<n*S,"32/64 mesh gap");
 }
}
// Different exact transverse source, identical initial lane packet.
const period=power(168), aliasN=2n*period+1n, aliasD=period+1n;
check(mod(aliasN*inv(aliasD,period),period)===1n,"transverse source alias");
for(const mesh of results){
 for(let i=0;i<mesh.N;i++){
  const [a,b]=coeff(i,mesh.N)[2];
  check(mod(a*aliasN*inv(b*aliasD,period)-a*inv(b,period),period)===0n,"paired source residues");
 }
 const [a,b]=mesh.obs[0].scaledBounds[1].map(BigInt);
 const [c,d]=mesh.obs[1].scaledBounds[1].map(BigInt);
 check(c>0n&&d<a,"shear decays at the two comparison times");
 for(const [lo,hi] of [[a,b],[c,d]]){
  // The triangular equilibrium evolution is linear in transverse momentum
  // along the fixed longitudinal path; the two exact real intervals separate.
  check(lo*aliasN>hi*aliasD,"real shear alias separates");
 }
}
return {results, alias:{sourceSizes:[8,16,32,64],sourcePrime:11,sourceDigits:168,separatedSampledShears:8}};
})();
console.log(JSON.stringify(results, null, 2));
