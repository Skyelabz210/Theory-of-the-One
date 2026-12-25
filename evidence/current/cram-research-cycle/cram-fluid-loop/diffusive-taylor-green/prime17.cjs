const data=(()=>{
const make=(n,f)=>Array.from({length:n},(_,i)=>f(i));
const m=4913;
const mod=(v,q=m)=>(v%q+q)%q;

const stencil=[];
for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++)for(let z=-1;z<=1;z++){
 const n=x*x+y*y+z*z;if(n<3)stencil.push([x,y,n===0?12:n===1?2:1]);
}
function run(N){
 const d=N<=16?1:2, Z=()=>Array(d).fill(0), C=x=>[mod(x),...Array(d-1).fill(0)],one=C(1);
 const inputOrder=Math.min(16,N);
 const mp=(x,n,q)=>{let z=1;for(;n;n>>=1,x=x*x%q)if(n&1)z=z*x%q;return z;};
 let a=mp(3,16/inputOrder,17);
 for(let h=17;h<m;h*=17)while(mp(a,inputOrder,h*17)!==1)a+=h;
 const plus=(u,v)=>u.map((x,i)=>mod(x+v[i]));
 const sc=(u,k,q=m)=>u.map(x=>mod(x*k,q));
 function mul(u,v,q=m){
  const w=Array(2*d-1).fill(0);
  for(let i=0;i<d;i++)if(u[i])for(let j=0;j<d;j++)w[i+j]+=u[i]*v[j];
  for(let i=w.length-1;i>=d;i--){const x=mod(w[i],q);w[i-d]+=a*x;}
  return w.slice(0,d).map(x=>mod(x,q));
 }
 function pow(u,k,q=m){
  let v=one;
  for(;k>0;k=Math.floor(k/2),u=mul(u,u,q))if(k%2)v=mul(u,v,q);
  return v;
 }
 // Inverse on the base lane mod 17: extended Euclid on the element and the ring's relation.
 function euclid(u,relation){
  const at=x=>mod(x,17);
  const unit=x=>{let a=x,b=17,s=1,t=0;while(b){const q=Math.floor(a/b);[a,b,s,t]=[b,a-q*b,t,s-q*t];}return at(s);};
  const trim=v=>{while(v.length&&!v[v.length-1])v.pop();return v;};
  let r=relation.map(at),s=trim(u.map(at)),t=[],v=[1];
  while(s.length>1){
   const k=unit(s[s.length-1]),a=r.slice(),c=Array.from({length:relation.length},(_,i)=>t[i]??0);
   while(a.length>=s.length){
    const h=a.length-s.length,q=at(a[a.length-1]*k);
    s.forEach((x,i)=>{a[i+h]=at(a[i+h]-q*x);});
    v.forEach((x,i)=>{if(x)c[i+h]=at(c[i+h]-q*x);});
    trim(a);
   }
   [r,s,t,v]=[s,a,v,c];
  }
  if(!s.length)throw Error('nonunit');
  const k=unit(s[0]);
  return u.map((_,i)=>at((v[i]??0)*k));
 }
 const relation=make(d+1,i=>i===d?1:i===0?-a:0); // z^d - a
 function inv(u){
  if(u.every(x=>x%17===0))return null;
  let v=euclid(u,relation);
  for(const q of [289,4913])v=mul(v,plus(C(2),sc(mul(u,v,q),-1,q)),q);
  if(mul(u,v).join()!==one.join())throw Error('invalid reciprocal');
  return v;
 }
 const z=d===1?C(a):[0,1],zp=make(N,i=>pow(z,i)), ii=zp[N/4];
 if(pow(z,N/2).join()!==C(-1).join())throw Error('order');
 const i2=inv(C(2))[0],i72=inv(C(72))[0],ino=inv(C(N))[0],iq=inv(C(4*N*N))[0];
 const cs=make(N,i=>[sc(plus(zp[i],zp[(N-i)%N]),i2), sc(mul(plus(zp[i],sc(zp[(N-i)%N],-1)),ii),-i2)]);
 const source=make(N*N,i=>{
  const x=Math.floor(i/N),y=i%N;
  const rho=plus(one,sc(plus(cs[2*x%N][0],cs[2*y%N][0]),3*iq));
  return [rho,sc(mul(cs[x][1],cs[y][0]),ino),sc(mul(cs[x][0],cs[y][1]),-ino)];
 });
 let matches=0,outputs=[], state=source; const initialPoles=source.filter(x=>x[0].every(v=>v%17===0)).length;
 function step(xs,st,invAt){
  const ys=make(N*N,()=>[Z(),Z(),Z()]);
  for(let i=0;i<N*N;i++){
   const [rho,j,k]=xs[i],norm=plus(mul(j,j),mul(k,k)), rr=invAt?.[i];
   for(const [x,y,w] of st){
    const t=plus(sc(j,x),sc(k,y));
    const nonlin=plus(sc(mul(t,t),9),sc(norm,-3));
    const f=sc(rr?plus(plus(sc(rho,2),sc(t,6)),mul(nonlin,rr)):mul(rho,plus(plus(C(2),sc(t,6)),nonlin)),w*i72);
    const dst=ys[((Math.floor(i/N)+x+N)%N)*N+(i%N+y+N)%N];
    dst[0]=plus(dst[0],f);dst[1]=plus(dst[1],sc(f,x));dst[2]=plus(dst[2],sc(f,y));
   }
  }
  return ys;
 }
 const st=[];for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++)st.push([x,y,(x===0?4:1)*(y===0?4:1)]);
 function read(f){
  const q=N/4, to=(x,y,j)=>{const [r,...u]=f[x*N+y];const v=inv(r);return v?mul(u[j-1],v):null;};
  const pts=[to(q+1,q,2),to(q-1,q,2),to(q,q+1,1),to(q,q-1,1)];
  const pressure=sc(plus(f[0][0],sc(f[q*N+q][0],-1)),N*N*inv(C(192))[0]);
  const vorticity=pts.includes(null)?null:sc(plus(plus(pts[0],sc(pts[1],-1)),plus(sc(pts[2],-1),pts[3])),N*N*inv(C(16))[0]);
  return {pressure,vorticity};
 }
 for(let t=0;t<N*N/32;t++){
  const inverts=t===0?null:state.map(s=>inv(s[0]));
  if(inverts?.includes(null))return {N,d,t,matches,initialPoles,refusal:inverts.flatMap((v,i)=>v?[]:[i]),outputs};
  const prod=step(state,st,inverts),ref=step(state,stencil,inverts);
  for(let i=0;i<N*N;i++)for(let j=0;j<3;j++){if(prod[i][j].join()!==ref[i][j].join())throw Error('projection');matches++;}
  state=prod;
  if(t+1===N*N/64||t+1===N*N/32)outputs.push(read(state));
 }
 return {N,d,matches,initialPoles,outputs};
}
return [8,16,32].map(run);
})();
console.log(JSON.stringify(data,null,2));
