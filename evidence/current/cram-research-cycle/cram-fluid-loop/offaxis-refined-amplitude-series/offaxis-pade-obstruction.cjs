
const assert=(x,m)=>{if(!x)throw Error(m)};
const p=BigInt(process.argv[2]||193), M=Number(process.argv[3]||40);
const mod=x=>((x%p)+p)%p;
function pow(x,n){let r=1n;for(;n;n>>=1n,x=mod(x*x))if(n&1n)r=mod(r*x);return r;}
const iv=x=>{let a=mod(x),b=p,s=1n,t=0n;while(b){const q=a/b;[a,b,s,t]=[b,a-q*b,t,s-q*t];}assert(a===1n,"nonunit");return mod(s);}; // extended Euclid
let z=2n;while(pow(z,8n)!==p-1n)z++;
const cs=j=>{j=BigInt((j%16+16)%16);return mod(pow(z,j)+pow(z,(16n-j)%16n));},sn=j=>cs(4-j);
const at=(x,y)=>((x&15)<<4)+(y&15),xy=i=>[i>>4,i&15],grid=Array.from({length:256},(_,i)=>i);
const map=grid.map(()=>null), reps=[];
function tr(i,g){let [x,y]=xy(i);if(g&2)[x,y]=[y+8,x+8];if(g&1)[x,y]=[-x,-y];return at(x,y);}
for(const i of grid)if(!map[i]){const j=reps.length,S=new Set();for(let g=0;g<4;g++){const k=tr(i,g);S.add(k);if(!map[k])map[k]=[j,g];}reps.push({i,w:BigInt(S.size)});}
const zero=()=>Array(M+1).fill(0n), inv72=iv(72n);
function mul(a,b){const c=zero();for(let i=0;i<=M;i++)if(a[i])for(let j=0;j<=M-i;j++)if(b[j])c[i+j]+=a[i]*b[j];return c.map(mod);}
function inverse(a){assert(a[0]===1n,"unit constant");const c=zero();c[0]=1n;for(let i=1;i<=M;i++){let x=0n;for(let j=1;j<=i;j++)x+=a[j]*c[i-j];c[i]=mod(-x);}return c;}

function run(packed){
 const sites=packed?reps.map(x=>x.i):grid, group=[];
 for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++)if(packed)group.push([x,y,BigInt((x===0?4:1)*(y===0?4:1))]);else for(let z=-1;z<=1;z++){const r=x*x+y*y+z*z;if(r<3)group.push([x,y,r===0?12n:r===1?2n:1n]);}
 let state=sites.map(i=>{const [x,y]=xy(i),R=zero(),U=zero(),V=zero();
 R[0]=1n;R[2]=mod(-3n*(cs(3*x+3*y)+9n*cs(y-x))*iv(mod(16384n)));
 U[1]=mod((2n*sn(x+2*y)+sn(2*x+y))*iv(mod(128n)));
 V[1]=mod((-sn(x+2*y)-2n*sn(2*x+y))*iv(mod(128n)));
 U[3]=mod(R[2]*U[1]);V[3]=mod(R[2]*V[1]);return [R,U,V];});
 for(let t=0;t<4;t++){
  const aux=state.map(([R,U,V])=>{const A=inverse(R);return [R,U,V,mul(mul(U,U),A),mul(mul(V,V),A),mul(mul(U,V),A)];});
  state=sites.map(i=>{const [x,y]=xy(i);const out=[zero(),zero(),zero()];for(const [dx,dy,w] of group){
   const k=at(x-dx,y-dy), [j,g]=packed?map[k]:[k,0], [R,u,v,X,Y,W]=aux[j],a=BigInt(dx),b=BigInt(dy),sn=g&1?-1n:1n;
   const U=g&2?v:u,V=g&2?u:v,S=g&2?Y:X,T=g&2?X:Y;
   for(let h=0;h<=M;h++){
    const f=w*(2n*R[h]+6n*sn*(a*U[h]+b*V[h])+(9n*a*a-3n)*S[h]+(9n*b*b-3n)*T[h]+18n*a*b*W[h]);
    out[0][h]+=f;out[1][h]+=a*f;out[2][h]+=b*f;
   }
  }return out.map(x=>x.map(z=>mod(z*inv72)));});
 }
 return [[3,3],[-1,1]].map(([qx,qy])=>{
  const out=zero(), x=BigInt(qx),y=BigInt(qy);
  for(const [j,i] of sites.entries()){
   const [X,Y]=xy(i), [R,U,V]=state[j], u=mul(U.map((a,k)=>mod(x*a+y*V[k])),inverse(R)), q=mul(u,u),h=cs(qx*X+qy*Y)*(packed?reps[j].w:1n);
   for(let k=0;k<=M;k++)out[k]+=q[k]*h;
  }
  const norm=iv(mod(-64n*(x*x+y*y)));
  const vals=out.map(a=>mod(a*norm)); assert(vals.every((x,k)=>k%2===0||x===0n),"pressure parity");
  return vals.filter((_,k)=>k%2===0);
 });
}
function det(mat){
 const A=mat.map(row=>[...row]);let d=1n;
 for(let j=0;j<A.length;j++){
  const i=A.findIndex((a,k)=>k>=j&&a[j]!==0n);if(i<0)return 0n;
  if(i!==j){[A[i],A[j]]=[A[j],A[i]];d=mod(-d);}
  d=mod(d*A[j][j]);const b=iv(A[j][j]);for(let k=j+1;k<A.length;k++){const m=mod(A[k][j]*b);for(let l=j;l<A.length;l++)A[k][l]=mod(A[k][l]-m*A[j][l]);}
 }return d;
}
function rank(mat){
 const A=mat.map(row=>[...row]);let r=0;
 for(let j=0;j<A[0].length&&r<A.length;j++){
  const i=A.findIndex((a,k)=>k>=r&&a[j]!==0n);if(i<0)continue;
  [A[i],A[r]]=[A[r],A[i]];
  const b=iv(A[r][j]);for(let k=r+1;k<A.length;k++){const m=mod(A[k][j]*b);for(let l=j;l<A[k].length;l++)A[k][l]=mod(A[k][l]-m*A[r][l]);}
  r++;
 }
 return r;
}
const values=run(process.env.FULL!=="1");
const targets=values.map(vals=>{
 const ds=[];
 for(let n=0;2*n+1<vals.length;n++){
  const mat=Array.from({length:n+1},(_,i)=>Array.from({length:n+1},(_,j)=>vals[i+n+1-j]));
  ds.push(det(mat).toString());
 }
 return {coefficients:vals.map(String),squareDiagonalDet:ds};
});
const commonRank=M>=130?rank(values.flatMap(v=>Array.from({length:33},(_,k)=>Array.from({length:65},(_,j)=>v[33+k-j]??0n)))):null;
if(M===130&&[193n,257n].includes(p)){
 const want=p===193n?["96","61"]:["58","89"];
 assert(targets.every((x,k)=>x.squareDiagonalDet[32]===want[k]),"nonzero Padé determinant replay");
 assert(commonRank===65,"shared degree-cap rank");
}
console.log(JSON.stringify({p:String(p),primitive16:String(z),M,full:process.env.FULL==="1",commonRank,targets}));

