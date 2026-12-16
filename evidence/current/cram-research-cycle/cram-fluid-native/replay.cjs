const laneOnly=process.argv.includes("--lane-only"), emit=console.log;

"use strict";
const insist=(x,m)=>{if(!x)throw Error(m)};
const abs=x=>x<0n?-x:x;
const mod=(x,m)=>(x%m+m)%m;
function gcd(a,b){while(b)[a,b]=[b,a%b];return abs(a)}
function inv(a,m){let [r,s,u,v]=[m,mod(a,m),0n,1n];while(s){const q=r/s;[r,s,u,v]=[s,r-q*s,v,u-q*v]}insist(r===1n,"nonunit");return mod(u,m)}
const S=[2n,3n,5n,7n,11n,13n], M=30030n, D=1n<<64n;
function prime(p){for(let i=3n;i*i<=p;i+=2n)if(p%i===0n)return false;return p%2n!==0n}
let sisters=[17n], capacity=M*17n, largest=D*6n**256n;
for(let p=2147483647n;capacity<=2n*largest;p-=2n)if(p%64n===1n && prime(p)){sisters.push(p);capacity*=p}
const lanes=S.concat(sisters);
const prod=a=>a.reduce((p,q)=>p*q,1n);
const C=prod(sisters);
const basis=(ps,m)=>ps.map(p=>m/p*inv(m/p,p));
const pBasis=basis(S,M), kBasis=basis(sisters,C), inverses=sisters.map(p=>inv(M,p));
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0n);
function lift(reads,B,indices=sisters.map((_,i)=>i)){
  const r=mod(dot(reads.slice(0,6),pBasis),M);
  if(indices.length===0)throw Error("missing sister capacity");
  const c=prod(indices.map(i=>sisters[i])), period=M*c;
  if(period<=2n*B)throw Error("insufficient signed capacity");
  const kb=c===C?kBasis:basis(indices.map(i=>sisters[i]),c);
  const k=mod(dot(indices.map(i=>mod((reads[6+i]-r)*inverses[i],sisters[i])),kb),c);
  let x=r+M*k;
  if(x>period/2n)x-=period;
  insist(abs(x)<=B,"bound mismatch");
  return x;
}
function advance(v,T,p){
  const n=v.length; let w=new Array(n);
  for(let t=0;t<T;t++){
    for(let i=0;i<n;i++)w[i]=(v[(i+n-1)%n]+4n*v[i]+v[(i+1)%n])%p;
    [w,v]=[v,w];
  }
  return v[0];
}
function power(x,k,p){
  let y=1n;
  for(;k;k>>=1){if(k&1)y=y*x%p;x=x*x%p;}
  return y;
}
// For a compatible sister, diagonalize the stencil and jump directly to
// the requested time. Only the x=0 inverse coefficient is evaluated.
function spectralAtZero(v,T,p){
  const N=v.length,n=BigInt(N);
  insist((p-1n)%n===0n,"missing transform root");
  let w=1n;
  for(let g=2n;power(w,N>>1,p)===1n;g++)w=power(g,Number((p-1n)/n),p);
  for(let i=1,j=0;i<N;i++){
    let bit=N>>1;
    for(;j&bit;bit>>=1)j^=bit;
    j^=bit;
    if(i<j)[v[i],v[j]]=[v[j],v[i]];
  }
  for(let len=2;len<=N;len<<=1){
    const stride=power(w,N/len,p);
    for(let i=0;i<N;i+=len){
      let z=1n;
      for(let j=0;j<len/2;j++,z=z*stride%p){
        const a=v[i+j], b=v[i+j+len/2]*z%p;
        v[i+j]=(a+b)%p; v[i+j+len/2]=mod(a-b,p);
      }
    }
  }
  let z=1n, zi=1n, sum=0n;
  const wi=inv(w,p);
  for(let k=0;k<N;k++,z=z*w%p,zi=zi*wi%p){
    sum=(sum+v[k]*power((4n+z+zi)%p,T,p))%p;
  }
  return sum*inv(n,p)%p;
}
function direct(v,T){
  const n=v.length;
  for(let t=0;t<T;t++)v=v.map((x,i)=>v[(i+n-1)%n]+4n*x+v[(i+1)%n]);
  return v[0];
}
// Rational intervals only for independent source setup and reference, never the lane core.
const Q=10n**32n;
function arctanInterval(b){
  let lo=0n,hi=0n;
  for(let j=0n;j<64n;j++){
    const den=(2n*j+1n)*b**(2n*j+1n), l=Q/den;
    if(j%2n===0n){lo+=l;hi+=l+1n}else{lo-=l+1n;hi-=l}
  }
  insist(129n*b**129n>Q,"atan tail bound"); return [lo,hi+1n];
}
const [a,b]=arctanInterval(5n),[c,d]=arctanInterval(239n);
const pi=[16n*a-4n*d,16n*b-4n*c];
const floor=(x,y)=>(x-mod(x,y))/y, ceil=(x,y)=>-floor(-x,y);
function cosInterval(x){  // x/Q in [0, pi], x exact
  let lo=0n,hi=0n,fac=1n;
  for(let j=0n;j<48n;j++){
    if(j)fac*=2n*j*(2n*j-1n);
    const num=Q*x**(2n*j), den=Q**(2n*j)*fac,l=num/den;
    if(j%2n===0n){lo+=l;hi+=l+1n}else{lo-=l+1n;hi-=l}
  }
  for(let j=95n;j<=96n;j++)fac*=j;
  insist(Q*x**96n<Q**96n*fac,"cos tail bound");return [lo,hi+1n];
}
function expMinus(x){
  let lo=0n,hi=0n,fac=1n;
  for(let j=0n;j<48n;j++){
    if(j)fac*=j;
    const num=Q*x**j,den=Q**j*fac,l=num/den;
    if(j%2n===0n){lo+=l;hi+=l+1n}else{lo-=l+1n;hi-=l}
  }
  insist(Q*x**48n<Q**48n*fac*48n,"exp tail bound");return [lo,hi+1n];
}
const exact=[expMinus(ceil(pi[1]**2n,24n*Q))[0],expMinus(floor(pi[0]**2n,24n*Q))[1]];
let prior, rows=[], checks=0, updates=0, spectral=0, butterflies=0;
for(const N of [8,16,32,64]){
  const T=(N*N)>>4, n=BigInt(N), B=D*6n**BigInt(T);
  const u=Array.from({length:N},(_,j)=>{
    const k=BigInt(Math.min(j,N-j));
    const lo=cosInterval(ceil(2n*pi[1]*k,n))[0],hi=cosInterval(floor(2n*pi[0]*k,n))[1];
    // At pi the ceil may overshoot by < 200/Q. The Lipschitz bound
    // covers endpoint overshoot and any fixed-point angular rounding.
    const L=lo-256n,H=hi+256n;
    const x=floor((L+H)*D,2n*Q);
    insist(abs(x)<=D && abs(x*Q-L*D)<2n*Q && abs(x*Q-H*D)<2n*Q,"source certificate");
    return x;
  });
  let cap=M,count=0;
  while(cap<=2n*B)cap*=sisters[count++];
  const active=lanes.slice(0,6+count);
  const reads=active.map((p,i)=>{
    const v=u.map(x=>mod(x,p));
    if(i>=7){
      spectral++;
      butterflies+=(N>>1)*(N.toString(2).length-1);
      const val=spectralAtZero(v.slice(),T,p);
      if(!laneOnly)insist(val===advance(v,T,p),"spectral/direct lane mismatch");
      return val;
    }
    updates+=N*T;
    return advance(v,T,p);
  });
  const x=lift(reads,B,sisters.slice(0,count).map((_,i)=>i));
  if(!laneOnly){
    const expected=direct(u,T);
    insist(x===expected,"oracle mismatch");
    for(let i=0;i<reads.length;i++){insist(reads[i]===mod(expected,active[i]),"lane mismatch");checks++}
  }
  const err=[floor(x*Q,B)-exact[1]-ceil(2n*Q,D),ceil(x*Q,B)-exact[0]+ceil(2n*Q,D)];
  insist(err[0]>0n,"positive endpoint residual");
  if(prior)insist(prior[0]>14n*err[1] && prior[1]<17n*err[0],"refinement factor");
  prior=err;
  rows.push({grid:N,steps:T,lanes:active.length,numeratorBoundBits:B.toString(2).length,errorTimes1e18:[floor(err[0],10n**14n).toString(),ceil(err[1],10n**14n).toString()]});
}
let refused=false;try{lift([...S,...sisters].map(()=>0n),largest,[0])}catch(e){refused=e.message==="insufficient signed capacity"}insist(refused,"small checker mistaken for magnitude anchor");
for(const p of S)insist(gcd(M/p,17n)===1n && 17n*(M/p)>=M,"detector capacity");
// Independent four-channel pure integer control, with global scale raised to 4.
function nextControl(mid){
  const cells=[[1n,1n,1n,1n],mid,[1n,1n,1n,1n]], r=[0n,0n,0n,0n];
  for(let i=0;i<4;i++){
    const sx=i<2?1:-1, from=(2-sx+3)%3;
    r[i]=3n*cells[from][i]+cells[from][i^2];
  }
  return r[0]-r[1]+r[2]-r[3];
}
insist(nextControl([2n,0n,0n,2n])===4n && nextControl([0n,2n,2n,0n])===-4n,"stress control");
// A transverse impulse starts at equilibrium; weights for the x observer
// by y-velocity are (1,4,1)/6. Two streamed steps give 18/36 (full)
// vs (24+18)/72 (half). Check via an independent channel update.
function impulse(centerMultiplier,p){
  let v=[[0n,0n,0n],[1n,4n,1n],[0n,0n,0n],[0n,0n,0n],[0n,0n,0n]];
  const stream=w=>w.map((_,x)=>[-1,0,1].map((c,i)=>w[(x-c+5)%5][i]));
  v=stream(v);
  v=v.map(pop=>{
    const j=pop.reduce((a,b)=>a+b,0n);
    return pop.map((x,i)=>mod(centerMultiplier*6n*x+[1n,4n,1n][i]*j,p));
  });
  const num=stream(v)[1].reduce((a,b)=>a+b,0n);
  return mod(num,p);
}
for(const p of lanes){insist(impulse(0n,p)===18n%p && impulse(1n,p)===42n%p,"half/full impulse");}
emit(JSON.stringify({maxLanes:lanes.length,laneBits:31,laneOnly,oracleEndpointLaneChecks:checks,rows,steppedLaneSiteUpdates:updates,spectralLaneQueries:spectral,transformButterflies:butterflies,fourChannelJy:["1","-1"],halfVsFullImpulse:["7/12","1/2"],badAnchorRefused:refused,detector17:"six lanes at full primary window"},null,2));
