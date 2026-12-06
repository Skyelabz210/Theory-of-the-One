const data=((globalPrime,generator)=>{
const B=1n<<260n;
const fl=(n,d)=>n/d-(n<0n&&n%d!==0n?1n:0n);
const ce=(n,d)=>-fl(-n,d);
const I=(n,d=1n)=>[fl(n*B,d),ce(n*B,d)];
const A=([a,b],[c,d])=>[a+c,b+d];
const neg=([a,b])=>[-b,-a];
const sub=(u,v)=>A(u,neg(v));
const scale=([a,b],n,d=1n)=>n<0n?scale([-b,-a],-n,d):[fl(n*a,d),ce(n*b,d)];
function mul([a,b],[c,d]){
 const v=[a*c,a*d,b*c,b*d];
 let lo=v[0],hi=v[0];for(const t of v){if(t<lo)lo=t;if(t>hi)hi=t;}
 return [fl(lo,B),ce(hi,B)];
}
function square([a,b]){
 const q=a*a,r=b*b;
 return [a<=0n&&b>=0n?0n:fl(q<r?q:r,B),ce(q>r?q:r,B)];
}
function div([a,b],[c,d]){
 if(c<=0n)throw Error("density");
 return [fl(a*B,a>=0n?d:c),ce(b*B,b>=0n?c:d)];
}
function isqrt(n){
 if(n<0n)throw Error("root");
 if(n<2n)return n;
 let x=1n<<BigInt(Math.ceil(n.toString(2).length/2));
 for(;;){const y=(x+n/x)/2n;if(y>=x)return x;x=y;}
}
const sqrt=([a,b])=>{const u=isqrt(a*B),v=isqrt(b*B);return [u,v+(v*v===b*B?0n:1n)];};
const make=(n,f)=>Array.from({length:n},(_,i)=>f(i));
const lattice=[];
for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++)for(let c=-1;c<=1;c++){
 const g=a*a+b*b+c*c;if(g<3)lattice.push([a,b,g===0?12n:g===1?2n:1n]);
}
const grouped=[];
for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++){
 grouped.push([a,b,(a===0?4n:1n)*(b===0?4n:1n)]);
}
function trig(N){
 let c=I(0n);
 for(let n=4;n<N;n*=2)c=sqrt(scale(A(I(1n),c),1n,2n));
 const s=sqrt(sub(I(1n),square(c)));
 const list=[[I(1n),I(0n)]];
 for(let i=1;i<N;i++){
  const [x,y]=list.at(-1);
  list.push([sub(mul(x,c),mul(y,s)),A(mul(x,s),mul(y,c))]);
 }
 return list;
}
const p=globalPrime, M=p*p*p;
const mod=(x,m=M)=>(x%m+m)%m;
function pw(x,n,m=M){
 let v=1n;for(;n>0n;n>>=1n,x=x*x%m)if(n&1n)v=v*x%m;return v;
}
function inv(x,m=M){
 let a=mod(x,m),b=m,u=1n,v=0n;
 while(b){const q=a/b;[a,b]=[b,a-q*b];[u,v]=[v,u-q*v];}
 if(a!==1n)throw Error("nonunit");return mod(u,m);
}
function roots(N){
 const n=BigInt(N);
 let z=pw(generator,(p-1n)/n,p);
 const deriv=inv(mod(n*pw(z,n-1n,p),p),p);
 for(let H=p;H<M;H*=p)z=mod(z-H*mod((pw(z,n,H*p)-1n)/H*deriv,p),H*p);
 if(pw(z,n)!==1n||pw(z,n/2n)!==M-1n)throw Error("order");
 const i=pw(z,n/4n), d2=inv(2n), id2=inv(2n*i);
 return make(N,j=>{const a=pw(z,BigInt(j)),b=pw(z,BigInt((N-j)%N));return [mod((a+b)*d2),mod((a-b)*id2)];});
}
function stepR(xs,N,stencil){
 const ys=make(N*N,()=>[I(0n),I(0n),I(0n)]);
 for(let i=0;i<N*N;i++){
  const [r,j,k]=xs[i], norm=A(square(j),square(k)), R=scale(r,2n);
  for(const [a,b,w] of stencil){
   const z=A(scale(j,BigInt(a)),scale(k,BigInt(b)));
   const f=scale(A(A(r,scale(z,3n)),div(sub(scale(square(z),9n),scale(norm,3n)),R)),w,36n);
   if(f[0]<=0n)throw Error("population");
   const out=ys[((Math.floor(i/N)+a+N)%N)*N+(i%N+b+N)%N];
   out[0]=A(out[0],f);out[1]=A(out[1],scale(f,BigInt(a)));out[2]=A(out[2],scale(f,BigInt(b)));
  }
 }
 return ys;
}
function stepM(xs,N,stencil){
 const ys=make(N*N,()=>[0n,0n,0n]);
 const d=inv(72n);
 for(let i=0;i<N*N;i++){
  const [r,j,k]=xs[i], rr=inv(r), norm=j*j+k*k;
  for(const [a,b,w] of stencil){
   const z=BigInt(a)*j+BigInt(b)*k;
   const f=mod(d*w*(2n*(r+3n*z)+(9n*z*z-3n*norm)*rr));
   const out=ys[((Math.floor(i/N)+a+N)%N)*N+(i%N+b+N)%N];
   out[0]+=f;out[1]+=BigInt(a)*f;out[2]+=BigInt(b)*f;
  }
 }
 return ys.map(x=>x.map(v=>mod(v)));
}
function atanInv(q){
 let v=I(0n);
 for(let k=0;k<112;k++){const d=BigInt(2*k+1)*q**BigInt(2*k+1);v=A(v,I(k%2?-1n:1n,d));}
 return A(v,[0n,1n]);
}
const pi=sub(scale(atanInv(5n),16n),scale(atanInv(239n),4n));
function expMinus(x){
 let t=I(1n),s=t;
 for(let j=1;j<=96;j++){
  t=scale(mul(t,x),1n,BigInt(j));s=A(s,j%2?neg(t):t);
 }
 return A(s,[-1n,0n]);
}

const EPS=32n;
function analytic(tick,N){
 const t=scale(square(pi),10n*BigInt(tick),3n*BigInt(N)**2n);
 // On t_phys <= 1/4 the pressure exponent is less than 3, and
 // 3^97/97! is less than 2^-260; expMinus uses degree 96.
 const decay=expMinus(t), pr=expMinus(scale(t,2n));
 return [scale(pr,-1n,2n*EPS*EPS),scale(pr,-9n,2n*EPS*EPS),scale(mul(pi,decay),-10n,EPS)];
}
function init(N,t,z){
 const V=8n, n=BigInt(N), den=2n*EPS**2n*n*n;
 const e=inv(EPS*n), d=inv(den);
 const rr=[], mm=[];
 for(let i=0;i<N*N;i++){
  const x=Math.floor(i/N),y=i%N, a=(x+2*y)%N,b=(2*x+y)%N, plus=(3*(x+y))%N,minus=(y-x+N)%N;
  const rho=sub(I(1n),scale(A(t[plus][0],scale(t[minus][0],9n)),3n*V*V,den));
  const uy=scale(A(t[a][1],scale(t[b][1],2n)),-V,EPS*n);
  const ux=scale(A(scale(t[a][1],2n),t[b][1]),V,EPS*n);
  rr.push([rho,mul(rho,ux),mul(rho,uy)]);
  const r=mod(1n-3n*V*V*(z[plus][0]+9n*z[minus][0])*d);
  mm.push([r,mod(r*(2n*z[a][1]+z[b][1])*V*e),mod(-r*(z[a][1]+2n*z[b][1])*V*e)]);
 }
 return [rr,mm];
}
const Q=[[3,3],[-1,1],[2,0],[0,2]];
const parse=({lo,hi})=>[BigInt(lo),BigInt(hi)];
const signAbs=([a,b])=>a>=0n?[a,b]:b<=0n?[-b,-a]:[0n,-a>b?-a:b];
const imax=([a,b],[c,d])=>[a>c?a:c,b>d?b:d];
const fmt=([a,b])=>({lo:String(a),hi:String(b),display:[Number(a)/Number(B),Number(b)/Number(B)]});
function readReal(N,t,state){
 const n=BigInt(N), modes=Q.map(()=>[I(0n),I(0n),I(0n)]), vort=[I(0n),I(0n)];
 let minDensity=B*2n;
 for(let i=0;i<state.length;i++){
   const x=Math.floor(i/N),y=i%N,[r,j,k]=state[i],u=scale(div(j,r),n,8n),v=scale(div(k,r),n,8n);
   if(r[0]<minDensity)minDensity=r[0];
   const xy=mul(u,v),xx=square(u),yy=square(v), s=t[(x+2*y)%N][1];
   vort[0]=A(vort[0],mul(u,s));vort[1]=A(vort[1],mul(v,s));
   for(let m=0;m<Q.length;m++){
     const [a,b]=Q[m],h=BigInt(a),k=BigInt(b),c=t[((a*x+b*y)%N+N)%N][0];
     const diag=A(scale(xx,h*h),scale(yy,k*k)), cross=scale(xy,2n*h*k);
     modes[m][0]=A(modes[m][0],mul(c,A(diag,cross)));
     modes[m][1]=A(modes[m][1],mul(c,diag));
     modes[m][2]=A(modes[m][2],mul(c,sub(r,I(1n))));
   }
 }
 return {pressure:modes.map((m,i)=>{const [a,b]=Q[i],g=BigInt(a*a+b*b);return [...m.slice(0,2).map(x=>scale(x,-2n,n*n*g)),scale(m[2],1n,96n)];}),
 vorticity:scale(mul(pi,sub(vort[1],scale(vort[0],2n))),4n,n*n),minDensity};
}
function readLane(N,z,state,expanded){
 const n=BigInt(N), total=Q.map(()=>[0n,0n,0n]);let ux=0n,uy=0n;
 for(let i=0;i<state.length;i++){
   const x=Math.floor(i/N),y=i%N,[r,j,k]=state[i],rinv=inv(r),u=mod(j*rinv*n*inv(8n)),v=mod(k*rinv*n*inv(8n));
   const s=z[(x+2*y)%N][1];ux+=u*s;uy+=v*s;
   for(let m=0;m<Q.length;m++){
     const [a,b]=Q[m],h=BigInt(a),k=BigInt(b),ax=((a*x)%N+N)%N,by=((b*y)%N+N)%N;
     const c=expanded?mod(z[ax][0]*z[by][0]-z[ax][1]*z[by][1]):z[(ax+by)%N][0];
     const diag=h*h*u*u+k*k*v*v;
     total[m][0]+=c*(expanded?diag+2n*h*k*u*v:(h*u+k*v)**2n);
     total[m][1]+=c*diag;
     total[m][2]+=c*(r-1n);
   }
 }
 return [...total.flatMap((t,i)=>{const [a,b]=Q[i],g=BigInt(a*a+b*b);return [...t.slice(0,2).map(x=>mod(-2n*x*inv(n*n*g))),mod(t[2]*inv(96n))];}),mod(4n*(uy-2n*ux)*inv(n*n))];
}
function run(N){
 const t=trig(N),z=roots(N);
 let [real,lane]=init(N,t,z), ref=lane.map(a=>a.slice());
 const primeOnly=process.env.CRAM_MOD_ONLY==='1';
 const N2=N*N,n=BigInt(N),begin=N2/64,end=N2/32;
 const peaks=Array.from({length:7},()=>I(0n)), integrals=Array.from({length:7},()=>I(0n));
 let prev=null, minDensity=2n*B, comparisons=0, stateComparisons=0;
 const out=[];
 for(let k=0;k<=end;k++){
   if(k>0){
    if(!primeOnly)real=stepR(real,N,lattice);
    lane=stepM(lane,N,grouped); ref=stepM(ref,N,lattice);
   }
   const sum=[0n,0n,0n];
   for(let i=0;i<lane.length;i++)for(let f=0;f<3;f++){
     if(lane[i][f]!==ref[i][f])throw Error("full population state parity");
     sum[f]+=lane[i][f];stateComparisons++;
   }
   if(mod(sum[0])!==n*n||mod(sum[1])!==0n||mod(sum[2])!==0n)throw Error("conservation");
   if(k!==0&&k<begin)continue;
   const x=readLane(N,z,lane,false),y=readLane(N,z,ref,true);
   if(!x.every((w,i)=>w===y[i]))throw Error("stress identity");
   comparisons+=x.length;
   if(k===0 && N>=16){
    const want=[mod(-inv(2n*EPS**2n)),mod(2n*inv(EPS**2n)),mod(-inv(2n*EPS**2n)),
       mod(-9n*inv(2n*EPS**2n)),mod(-2n*inv(EPS**2n)),mod(-9n*inv(2n*EPS**2n)),0n,0n,0n,0n,0n,0n,mod(-10n*inv(EPS))];
    if(!x.every((w,i)=>w===want[i]))throw Error("launch trapped mode control");
   }
   if(primeOnly){out.push({k,lane:x.map(String)});continue;}
   const meas=readReal(N,t,real), expected=analytic(k,N);
   if(meas.minDensity<minDensity)minDensity=meas.minDensity;
   const p=meas.pressure;
   const err=[...p.slice(0,2).flatMap((r,i)=>r.map(w=>sub(w,expected[i]))),sub(meas.vorticity,expected[2])];
   out.push({k,lane:x.map(String),err:err.map(fmt),axial:p.slice(2).map(m=>m.map(fmt))});
   if(k<begin)continue;
   err.forEach((e,i)=>{
    peaks[i]=imax(peaks[i],signAbs(e));
    if(prev)integrals[i]=A(integrals[i],scale(A(A(square(prev[i]),mul(prev[i],e)),square(e)),8n,3n*n*n));
   });
   prev=err;
 }
 return {N,modulus:String(M),comparisons,stateComparisons,minDensityLowerDyadic:String(minDensity),peaks:primeOnly?null:peaks.map(fmt),integrals:primeOnly?null:integrals.map(fmt),out};
}
const grids=process.argv.slice(2).map(Number);
if(grids.some(N=>![8,16,32,64].includes(N))||!grids.length)throw Error("expected mesh integers 8/16/32/64");
return grids.map(run);
})(...(process.env.CRAM_SPLIT_PRIME==='second'?[2013265921n,31n]:[998244353n,3n]));
console.log(JSON.stringify(data));
