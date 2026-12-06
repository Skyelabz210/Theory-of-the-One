const n=16, N=n*n, modes=[[3,3],[-1,1]], p=11n, D=16384n*128n**2n*72n;
const abs=x=>x<0n?-x:x, len=x=>abs(x).toString(2).length, gcd=(a,b)=>{a=abs(a);b=abs(b);while(b)[a,b]=[b,a%b];return a;},lcm=(a,b)=>a/gcd(a,b)*b;
const mod=(x,m)=>(x%m+m)%m, Z=[0n,0n,0n,0n], U=[1n,0n,0n,0n], alpha=[0n,1n,0n,0n];
const C=x=>[x,0n,0n,0n], at=(x,y)=>((x&15)<<4)+(y&15), xy=i=>[i>>4,i&15], all=Array.from({length:N},(_,i)=>i);
const g=[], f=[];for(let x=-1;x<=1;x++)for(let y=-1;y<=1;y++){g.push([x,y,BigInt((x===0?4:1)*(y===0?4:1))]);for(let z=-1;z<=1;z++){let d=x*x+y*y+z*z;if(d<3)f.push([x,y,d===0?12n:d===1?2n:1n]);}}
const nbr=all.map(i=>g.map(([x,y])=>at((i>>4)-x,(i&15)-y)));
function ring(P){
 const rd=x=>P?mod(x,P):x;
 const A=(u,v)=>u.map((x,i)=>rd(x+v[i])), S=(u,t)=>u.map(x=>rd(x*t)), E=(u,v)=>u.every((x,i)=>x===v[i]);
 const M=(u,v)=>{const a=Array(7).fill(0n);for(let i=0;i<4;i++)for(let j=0;j<4;j++)a[i+j]+=u[i]*v[j];for(let i=6;i>=4;i--){const t=rd(a[i]);a[i-4]-=2n*t;a[i-2]+=4n*t;}return a.slice(0,4).map(rd);};
 const sum=xs=>xs.reduce(A,Z), sq=u=>M(u,u);
 function conj(u){ // alpha -> alpha^3 - 3 alpha ; alpha^2 -> 4-alpha^2 ; alpha^3 -> 3 alpha^3 -10 alpha
  return [rd(u[0]+4n*u[2]),rd(-3n*u[1]-10n*u[3]),rd(-u[2]),rd(u[1]+3n*u[3])];
 }
 const adj=u=>{const v=conj(u),w=conj(v);return M(M(v,w),conj(w));};
 const norm=u=>{const v=M(u,adj(u));if(v.slice(1).some(x=>x!==0n))throw Error("norm nonrational");return v[0];};
 const cs=[C(2n),alpha];for(let j=2;j<16;j++)cs.push(A(M(alpha,cs[j-1]),S(cs[j-2],-1n)));
 const cos=i=>cs[i&15],sin=i=>cs[(4-i)&15];
 return {rd,A,S,E,M,sum,sq,adj,norm,cos,sin};
}
function launch(P,g){
 const {rd,A,S,M,sq,cos,sin}=ring(P);
 return all.map((i)=>{const [x,y]=xy(i),out=[Z,Z,Z];
  for(const [ex,ey,w] of g){
   const j=x-ex,k=y-ey,l=j+2*k,r=2*j+k;
   const rho=A(C(16384n),S(A(cos(3*(j+k)),S(cos(k-j),9n)),-3n));
   const u=A(S(sin(l),2n),sin(r)),v=A(S(sin(l),-1n),S(sin(r),-2n)),q=A(S(u,BigInt(ex)),S(v,BigInt(ey)));
   const B=A(A(C(2n*128n**2n),S(q,6n*128n)),A(S(sq(q),9n),S(A(sq(u),sq(v)),-3n)));
   const x0=S(M(rho,B),w);
   [1n,BigInt(ex),BigInt(ey)].forEach((e,k)=>out[k]=A(out[k],S(x0,e)));
  }
  return out;
 });
}
const SX=[[],all.map(()=>D)], HX=[[],all.map(()=>2n*D)], info=[];
const Hnorm=(h)=>h**4n, cp=(x,P)=>x>P/2n?x-P:x;
function budget(h){let a=0,b=len(h),M;while(a<b){const d=(a+b)>>1;if(p**BigInt(d)>h)b=d;else a=d+1;}return {d:a,M:p**BigInt(a)};}
function state(P,t,st=g){let out=launch(P,st);const rg=ring(P),{A,S,M,sq,adj}=rg;
 for(let r=1;r<t;r++){
  const q=out.map(([R,U,V])=>[R,U,V,adj(R),A(sq(U),sq(V))]);
  const parent=out;
  out=all.map(i=>{const [x,y]=xy(i); const z=[Z,Z,Z];for(const [ex,ey,w] of st){
    const j=at(x-ex,y-ey),[R,U,V,K,E]=q[j];
    const Q=A(S(U,BigInt(ex)),S(V,BigInt(ey))), B=A(S(M(A(R,S(Q,3n)),R),2n),A(S(sq(Q),9n),S(E,-3n)));
    const H=S(M(B,K),w*(SX[r+1][i]/(72n*SX[r][j]*NX[r][j]))); 
    [1n,BigInt(ex),BigInt(ey)].forEach((e,k)=>z[k]=A(z[k],S(H,e)));
   }return z;
  });
 }
 return out;
}
const NX=[], heightFactor=process.env.CRAM_TIGHT==='1'?56n:896n;
for(let t=1;t<=4;t++){
 const h=HX[t].reduce((a,b)=>a>b?a:b,0n), bound=2n*Hnorm(h), {d,M}=budget(bound);
 if(d>10000){info.push({t,refusal:true,needBits:len(M),digitBudget:d,scaleMaxBits:Math.max(...SX[t].map(len)),heightBits:len(h),budget:10000});break;}
 const R=state(M,t), rg=ring(M), ns=R.map(([x],i)=>{const y=cp(rg.norm(x),M);if(y<=0n||y>Hnorm(HX[t][i]))throw Error("norm outside admitted height "+t);return y;});
 const hs=SX[t], hold=193n**3n, rr=ring(hold), independent=state(hold,t,f);
 if(!independent.every(([R],i)=>rr.norm(R)===mod(ns[i],hold)))throw Error("full population norm mismatch");
 if(mod(ns[0]+M,hold)===rr.norm(independent[0][0]))throw Error("injected digit not detected");
 info.push({t,probe:d,probeBits:len(M),normMaxBits:Math.max(...ns.map(len)),heightBits:len(h),scaleMaxBits:Math.max(...hs.map(len)),distinctNorms:new Set(ns.map(String)).size,distinctScales:new Set(hs.map(String)).size,holdoutChecks:independent.length});
 NX[t]=ns;
 if(t===4)break;
 SX[t+1]=nbr.map(n=>72n*n.reduce((a,j)=>lcm(a,hs[j]*ns[j]),1n));
 HX[t+1]=nbr.map((nn,i)=>nn.reduce((a,j,k)=>a+=(SX[t+1][i]/(72n*hs[j]*ns[j]))*g[k][2]*heightFactor*HX[t][j]**5n,0n));
}
console.log(JSON.stringify(info));

