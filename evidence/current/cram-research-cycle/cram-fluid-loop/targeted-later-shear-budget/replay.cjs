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
const N=8, L0=2n,T0=8n**5n,C=T0/L0,R=10020n;
const gcd=(a,b)=>{while(b)[a,b]=[b,a%b];return a;};
const lcm=xs=>xs.reduce((a,b)=>a/gcd(a,b)*b,1n);
const prod=xs=>xs.reduce((a,b)=>a*b,1n);
const idx=i=>Math.min((i+N)%N,N-((i+N)%N));
const nb=i=>Array.from(new Set([idx(i-1),idx(i),idx(i+1)]));
const D1=6n*L0, initial=i=>{const [a,b]=coeff(idx(i),N)[0];if(a*L0%b)throw Error('longitudinal source denominator');return a*L0/b;};
const A1=make(5,i=>initial(i-1)+4n*initial(i)+initial(i+1));
const L2=make(4,i=>6n*D1*lcm(nb(i).map(j=>A1[j])));
const B2=L2.map(d=>R*d);
const groups=[0,1,2].map(nb), F3=groups.map(G=>6n*lcm(G.map(j=>L2[j])));
const L3bounds=groups.map((G,i)=>F3[i]*prod(G.map(j=>B2[j])));
const joint3=lcm(F3)*prod(B2), L4=6n*joint3*prod(L3bounds.map(b=>R*b));
const Amax=C*L4, H=R*(C/8n)*L4;

const boundR=R*L4, maxSingle=[boundR,2n*Amax].reduce((a,b)=>a>b?a:b);
let w=1;while(power(w)<=maxSingle)w++;
const M=power(w);
const [an,ad]=coeff(1,N)[2], sourceNumerator=an*T0/ad;
if(sourceNumerator===0n||mod((2n*M+1n)*inv(M+1n,M),M)!==1n||sourceNumerator*(2n*M+1n)%(M+1n)===0n)throw Error('source lattice alias exclusion');
function trial(cap,width,full=false){
 const m=power(width), obs=[];
 let [lane,P]=starts(N,cap,full), root=[], joint=null, ops=0;
 const mul=(u,v)=>{ops++;return mod(mod(u,m)*mod(v,m),m);};
 for(let t=1;t<=4;t++){
   [lane,P]=modStep(lane,N,2n,P,full);
   obs.push([t,P.w,P.e]);
   if(P.w < width+P.e)throw Error('declared target lane exhausted');
   if(full)continue;
   if(P.e!==0)throw Error('grouped source scale differs');
   const fields=i=>groupFields(lane[i]).map(x=>mod(x,m));
   if(t===2)root=L2.map((L,i)=>mul(L,fields(i)[0]));
   if(t===3){
      joint=root.reduce(mul,mod(6n*lcm(F3),m));
      for(let i=0;i<3;i++){
         const Li=groups[i].reduce((a,j)=>mul(a,root[j]),mod(F3[i],m));
         const Ai=mul(Li,fields(i)[0]);
         joint=mul(joint,Ai);
      }
      root=[];
   }
 }
 if(full)return {lane,P,obs};
 const d=mul(joint,groupFields(lane[1])[0]), raw=mul(C,mul(joint,groupFields(lane[1])[2]));
 const y=raw>m/2n?raw-m:raw;
 return {lane,P,obs,d,y,joint,ops};
}
const got=trial(w+4,w);
if(got.ops!==25)throw Error('unexpected shadow arithmetic count');
if(got.d<=0n||got.d>boundR||got.y> Amax||got.y< -Amax)throw Error('target out of source height bounds');
const den=(C/8n)*got.d,g=gcd(got.y<0n?-got.y:got.y,den);
const nu=got.y/g,de=den/g;
const m625=power(625),m626=power(626);
if(m625>2n*Amax*H||m626<=2n*Amax*H||M<=maxSingle||power(w-1)>maxSingle)throw Error('width boundary');
const read626=trial(630,626);
if(read626.y*de!==(C/8n)*read626.d*nu)throw Error('lift at the old wide budget differs');
let short;
try{trial(w+3,w)}catch(err){short=err.message}
if(short!=='declared target lane exhausted')throw Error('acquisition one-short should fail');
const readOldShort=trial(629,625);
if(readOldShort.P.w!==625)throw Error('former refusal precision');
if(nu*gcd(readOldShort.y,(C/8n)*readOldShort.d)!==readOldShort.y||de*gcd(readOldShort.y,(C/8n)*readOldShort.d)!==(C/8n)*readOldShort.d)throw Error('old budget check');
const full=trial(w+24,w,true), mAlign=M*power(full.P.e); let checks=0;
for(let i=0;i<N;i++){const f=project(full.lane[i],mAlign);for(let j=0;j<6;j++){
 if(mod(got.lane[i][j]*power(full.P.e),mAlign)!==f[j])throw Error('full modular comparator');checks++;
}}
let real=make(N,i=>reEq(coeff(i,N).map(z=>rat(...z))));
for(let t=0;t<4;t++)real=realStep(real,N,2n);
const [lo,hi]=envelope(real.map(realFields),N)[1];
if(!(lo*de<=nu*S&&nu*S<=hi*de))throw Error('real comparator mismatch');
return {shadowProducts:got.ops,w,initial:w+4,phase:got.obs,read626:read626.obs,oldOneShortNowWorks:629,newOneShortRefusal:short,checks,ref:full.obs,
  boundR:String(boundR),boundY:String(Amax),maxSingle:String(maxSingle),A4bits:got.d.toString(2).length,Y4bits:got.y.toString(2).length,
  nu:String(nu),de:String(de),refReal:[String(lo),String(hi)]};

})();
console.log(JSON.stringify(receipt,null,2));
