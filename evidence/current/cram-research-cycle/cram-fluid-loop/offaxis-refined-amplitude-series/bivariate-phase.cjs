const d=8,p=193n,M=p**3n,mod=n=>(n%M+M)%M;
const pow=(x,n,m)=>{let y=1n;for(;n;n>>=1n,x=x*x%m)if(n&1n)y=y*x%m;return y;};
const inv=x=>{let a=mod(x),b=M,s=1n,t=0n;while(b){const q=a/b;[a,b,s,t]=[b,a-q*b,t,s-q*t];}const y=mod(s);if(mod(x*y)!==1n)throw Error("unit");return y;}; // extended Euclid
const assert=(x,m)=>{if(!x)throw Error(m);};
let root=2n;while(pow(root,8n,p)!==p-1n)root++;
for(let q=p;q<M;q*=p)while(pow(root,16n,q*p)!==1n)root+=q;
const z=k=>pow(root,BigInt(k&15),M), C=k=>mod(z(k)+z(-k)), S=k=>C(4-k);
const cs=Array.from({length:16},(_,i)=>C(i)),sn=Array.from({length:16},(_,i)=>S(i));
const exps=[],ix={};for(let i=0;i<=d;i++)for(let j=0;j<=d-i;j++){ix[i+","+j]=exps.length;exps.push([i,j]);}
const table=exps.map(([i,j])=>exps.map(([k,l])=>ix[(i+k)+","+(j+l)]));
const Z=()=>exps.map(()=>0n);const scale=(a,k)=>a.map(x=>mod(k*x));
const add=(a,b)=>a.map((x,i)=>mod(x+b[i]));
const mul=(a,b)=>{let c=Z();for(let i=0;i<a.length;i++)if(a[i])for(let j=0;j<b.length;j++){const k=table[i][j];if(k!==undefined&&b[j])c[k]+=a[i]*b[j];}return c.map(mod);};
const recip=a=>{assert(a[0]===1n,"density base");const s=a.slice();s[0]=0n;let out=Z(),r=Z();r[0]=1n;for(let i=0;i<=d;i++){out=add(out,r);r=scale(mul(r,s),-1n);}return out;};
const acc=(a,b,k)=>{if(k)for(let i=0;i<a.length;i++)a[i]+=k*b[i];};
const W=[];for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++)for(let z=-1;z<=1;z++){const q=x*x+y*y+z*z;if(q<3)W.push([x,y,BigInt(q===0?12:q===1?2:1)]);}
const at=(x,y)=>((x&15)<<4)+(y&15),N=256, idx=Array.from({length:N},(_,i)=>i);
const inv128=inv(128n),inv16384=inv(16384n),inv72=inv(72n);
let state=idx.map(i=>{const x=i>>4,y=i&15,R=Z(),u=Z(),v=Z(),sa=sn[(x+2*y)&15],sb=sn[(2*x+y)&15];
 R[0]=1n;R[ix["1,1"]]=mod(-3n*inv16384*(cs[(3*x+3*y)&15]+9n*cs[(y-x)&15]));
 u[ix["1,0"]]=mod(2n*sa*inv128);u[ix["0,1"]]=mod(sb*inv128);
 v[ix["1,0"]]=mod(-sa*inv128);v[ix["0,1"]]=mod(-2n*sb*inv128);return [R,mul(R,u),mul(R,v)];});
let phase=0, conserved=0, obs=[];
for(let t=0;t<=4;t++){
 for(const i of idx)for(const [j,k] of [[i^128,0],[i^8,1]])for(let f=0;f<3;f++)for(const [m,e] of exps.entries()){
  assert(mod((e[k]%2?-1n:1n)*state[i][f][m])===state[j][f][m],"phase covariance");phase++;
 }
 for(let f=0;f<3;f++)for(let j=0;j<exps.length;j++){assert(mod(state.reduce((x,v)=>x+v[f][j],0n))===(f===0&&j===0?256n:0n),"conservation");conserved++;}
 if(t===4){const modes=[[3,3],[-1,1]];obs=modes.map(([a,b])=>{let sum=Z();for(const i of idx){const [R,U,V]=state[i],q=mul(add(scale(U,BigInt(a)),scale(V,BigInt(b))),recip(R));
 acc(sum,mul(q,q),cs[(a*(i>>4)+b*(i&15))&15]);}
 return scale(sum,inv(-64n*BigInt(a*a+b*b)));});break;}
 const next=idx.map(()=>[Z(),Z(),Z()]);for(const i of idx){
 const [R,U,V]=state[i],I=recip(R),X=mul(mul(U,U),I),Y=mul(mul(V,V),I),Z0=mul(mul(U,V),I);
 for(const [ax,ay,w] of W){const x=BigInt(ax),y=BigInt(ay),f=Z(),g=next[at((i>>4)+ax,(i&15)+ay)];
 acc(f,R,2n*w);acc(f,U,6n*x*w);acc(f,V,6n*y*w);acc(f,X,(9n*x*x-3n)*w);acc(f,Y,(9n*y*y-3n)*w);acc(f,Z0,18n*x*y*w);
 acc(g[0],f,1n);acc(g[1],f,x);acc(g[2],f,y);}
 }
 state=next.map(row=>row.map(a=>scale(a,inv72)));
}
const support=obs.map(r=>r.flatMap((x,k)=>{const [i,j]=exps[k];assert(!x||(i%2&&j%2),"observable forbidden parity");return x?[[i,j,x.toString()]]:[];}));
for(const row of obs)for(const [k,[i,j]] of exps.entries())assert(row[k]===row[ix[j+","+i]],"amplitude swap");
const diag=obs.map(r=>Array.from({length:d+1},(_,k)=>mod(r.reduce((s,x,i)=>exps[i][0]+exps[i][1]===k?s+x:s,0n)).toString()));
console.log(JSON.stringify({d,p:String(p),root:String(root),phase,conserved,support,diag}));
