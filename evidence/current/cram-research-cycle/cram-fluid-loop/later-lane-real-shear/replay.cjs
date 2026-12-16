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
const physical=[[1n,0n],[1n,1n],[3n,3n],[7n,5n],[13n,9n]];
for(let t=0;t<4;t++){
 const [D,U]=physical[t],[Dn,Un]=physical[t+1],r=10000n-D;
 if((D+U)*r+2n*U*U>Dn*r||D*r+3n*U*r+3n*U*U>3n*Un*r)throw Error('independent physical height bounds');
}
if(9996n**4n>=2n*9987n**4n||10013n>=R)throw Error('transverse height');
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
let w=1;while(power(w)<=2n*Amax*H)w++;
const result={Amax:String(Amax),H:String(H),L0:String(L0),T0:String(T0),A1:A1.map(String),L2:L2.map(String),groups,F3:F3.map(String),L4:String(L4),L4bits:L4.toString(2).length,w};
let [lane,P]=starts(N,w+4,false);const tape=[];
for(let t=0;t<4;t++){
 [lane,P]=modStep(lane,N,2n,P,false);
 tape.push([P.w,P.e,val(mod(groupFields(lane[1])[0],P.m),P.w)]);
}
const fld=lane.map(groupFields).map(z=>z.map(v=>mod(v,P.m)));
const d=val(fld[1][0],P.w),M=power(w);
if(P.w<d+w||d!==0||P.e!==0)throw Error('endpoint scale '+JSON.stringify(tape));
let [short,Pshort]=starts(N,w+3,false);
for(let t=0;t<4;t++) [short,Pshort]=modStep(short,N,2n,Pshort,false);
if(Pshort.w!==w-1||power(w-1)>2n*Amax*H)throw Error('one-short gate should refuse');
const residue=mod(8n*fld[1][2]*inv(fld[1][0]/power(d),M),M);

let [n0,n1,b0,b1]=[M,residue,0n,1n];let eea=0;
while(n1>Amax){const q=n0/n1;[n0,n1]=[n1,n0-q*n1];[b0,b1]=[b1,b0-q*b1];eea++;}
const [nu,de]=b1<0n?[-n1,-b1]:[n1,b1];
if(de<=0n||de>H||nu< -Amax||nu>Amax||gcd(de,M)!==1n||gcd(nu,de)!==1n||mod(nu-residue*de,M)!==0n)throw Error('certificate');
let real=make(N,i=>reEq(coeff(i,N).map(z=>rat(...z))));
for(let t=0;t<4;t++)real=realStep(real,N,2n);
let [full,F]=starts(N,w+24,true), count=0;
for(let t=0;t<4;t++)[full,F]=modStep(full,N,2n,F,true);
if(F.w<w+F.e)throw Error('full reference precision');
const mFull=M*power(F.e);
for(let i=0;i<N;i++) {const f=project(full[i],mFull); for(let j=0;j<6;j++){
 if(mod(lane[i][j]*power(F.e),mFull)!==f[j])throw Error('full modular comparator'); count++;
}}
const [n,b]=coeff(1,N)[2], Y=n*T0/b, aN=2n*M+1n,aD=M+1n;
if(Y===0n||mod(aN*inv(aD,M),M)!==1n||Y*aN%aD===0n) throw Error('source alias should violate lattice');
const [lo,hi]=envelope(real.map(realFields),N)[1];
if(!(lo*de<=nu*S&&nu*S<=hi*de))throw Error('independent full comparator');
return {...result,tape,oneShort:{initialized:w+3,reaches:Pshort.w,reconstructionAuthorized:false},fullModularReference:{initial:w+24,reaches:F.w,scale:F.e,comparisons:count},aliasExcluded:true,residue:String(residue),eea,initialWidth:w+4,numerator:String(nu),denominator:String(de),reference:[String(lo),String(hi)],fractionBits:[nu.toString(2).length,de.toString(2).length]};

})();
console.log(JSON.stringify(receipt,null,2));
