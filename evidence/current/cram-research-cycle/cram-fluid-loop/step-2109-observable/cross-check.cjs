'use strict';
const assert=require('node:assert/strict');

const permutations=(xs)=>xs.length?xs.flatMap((v,i)=>permutations(xs.filter((_,j)=>i!==j)).map(r=>[v,...r])):[[]];
const perms=permutations([0,1,2,3]);
const depths=[];
for(let i=0;i<3;i++)for(let j=i;j<3;j++)for(let k=j;k<3;k++)for(let l=k;l<3;l++)depths.push([i,j,k,l]);
function encodeDecode(x,g,B,cap){
 const p=11n,P=n=>p**BigInt(n), R=B.length, used=[], ds=[], zs=[], radices=[...Array(6).fill(P(cap)),P(3),...Array(6).fill(P(3))];
 for(const c of B){
   const v=c.map(z=>val(z,p,3)), a=Math.min(...v), row=v.indexOf(a);
   assert.ok(a<3&&!used.includes(row)&&c[row]===P(a)&&used.every(j=>c[j]===0n));
   ds.push(a);used.push(row);
   for(let i=0;i<4;i++)if(!used.includes(i))zs.push(c[i]);
 }
 const order=used.concat([0,1,2,3].filter(i=>!used.includes(i))), vs=ds.concat(Array(4-R).fill(2));
 const h=perms.findIndex(z=>z.join()===order.join()), j=depths.findIndex(z=>z.join()===vs.join());
 assert.ok(h>=0&&j>=0&&zs.length<=6);
 const slots=[...x,...g,BigInt(15*h+j),...zs,...Array(6-zs.length).fill(0n)];
 let N=slots.reduce((n,z,i)=>{assert.ok(z>=0n&&z<radices[i]);return n*radices[i]+z;},0n);
 const packetWidth=Math.ceil((P(6*cap+21)-1n).toString(2).length/8);
 let raw=Array(packetWidth).fill(0);
 for(let i=packetWidth-1;i>=0;i--){raw[i]=Number(N&255n);N>>=8n;}
 assert.equal(N,0n);
 N=raw.reduce((n,b)=>(n<<8n)+BigInt(b),0n);
 const out=radices.slice().reverse().map(r=>{const z=N%r;N/=r;return z;}).reverse();assert.equal(N,0n);
 const code=Number(out[6]), newP=perms[Math.floor(code/15)], dv=depths[code%15];
 let at=7, back=[], pivot=[];
 for(let j=0;j<R;j++){
   const row=newP[j];pivot.push(row);
   back.push([0,1,2,3].map(i=>i===row?P(dv[j]):pivot.includes(i)?0n:out[at++]));
 }
 assert.ok([...x,...g,...B.flat()].every((v,i)=>v===[...out.slice(0,6),...back.flat()][i]));
 return [out.slice(0,4),out.slice(4,6),back,packetWidth];
}
function direct(x,e,W,first){
 const p=11n,P=n=>p**BigInt(n),[D,J]=full(x), A=D.map(v=>10000n*P(e)+v),r=A.map(v=>val(v,p,W)),s=J.map(v=>val(v,p,W)), beta=first?0:Math.max(0,...r.map((v,i)=>v-2*s[i]));
 const H=first?0:Math.max(0,...r.map(v=>2*v-beta)); W-=H; assert.ok(W>0);
 const m=P(W), F=P(beta), h=inverse(2n,m),k=inverse(6n,m);
 const g=first?[0n,0n,0n]:r.map((v,i)=>{const z=P(v);assert.equal(F*J[i]*J[i]%z,0n);return mod((F*J[i]*J[i]/z)*inverse(2n*(A[i]/z),m),m)});
 const [i,j,l]=g,[u,v,z]=D,[a,b,c]=J;
 return {x:[F*h*(u+c-b)+j+l-2n*i,F*h*(v+a-c)+i+l-2n*j,F*k*(z-v)-F*h*a+l-j,F*k*(u-z)-F*h*b+i-l].map(t=>mod(t,m)), e:e+beta,W,r,s,g:[mod(i-l,m),mod(j-l,m)]};
}
const mod=(x,m)=>(x%m+m)%m;
function inverse(x,m) {
  // All scored experiments are over a power of 11.
  x=mod(x,m);
  let u=1n;
  while(u<11n && x*u%11n!==1n)u++;
  assert.ok(u<11n);
  let q=11n;
  while(q<m){q=q*q; if(q>m)q=m; u=mod(u*(2n-x*u),q);}
  return u;
}
function val(x,p,w){
  if(x===0n)return w;
  let k=0;while(k<w&&x%p===0n){k++;x/=p}return k;
}
function full([d0,d1,j0,j1]){return [[d0,d1,-d0-d1],[j0,j1,-j0-j1]]}

function run(cap,k,target,seed=0,limit=2600){
const p=11n, pow=n=>p**BigInt(n), ring=pow(cap), sm=pow(k), gm=pow(k+1);
let oldg=[0n,0n], ref=[1n,-1n,0n,0n],wref=1100,eref=0,packed=0, comparisons=0, poles=0,initialRaw=[1n,-1n,0n,0n],budget;
const axes=Array.from({length:4},(_,i)=>Array.from({length:4},(_,j)=>i===j?1n:0n));
let e=0,t=0,a=cap,x=[1n+BigInt(seed)*pow(cap-1),ring-1n,0n,0n],basis=axes,checks={},entries=0,maxPhysical=0,total=0, peaks=[];
const up=(d,j,g,b,m)=>{const half=inverse(2n,m),sixth=inverse(6n,m);return [0,1,0,1].map((i,k)=>{const l=(i+2)%3,r=(i+1)%3;
return mod(k<2?b*half*(d[i]+j[l]-j[r])+g[l]+g[r]-2n*g[i]:b*((d[l]-d[r])*sixth-j[i]*half)+g[l]-g[r],m)})};
function cols(img){
 let basis=[];
 while(img.length){
 let v=k,ii=0,jj=0;for(let i=0;i<img.length;i++)for(let j=0;j<4;j++){let u=val(img[i][j],p,k);if(u<v){v=u;ii=i;jj=j;}}
 if(v===k)break;
 const g=img.splice(ii,1)[0],h=pow(v),u=inverse(g[jj]/h,sm),b=g.map(z=>mod(z*u,sm));
 basis.push(b);
 img=img.map(y=>{assert.equal(y[jj]%h,0n);const c=y[jj]/h;return y.map((z,j)=>mod(z-c*b[j],sm))});
 }assert.ok(basis.length<=4);return basis;
}
for(t=0;t<limit;t++){
maxPhysical=Math.max(maxPhysical,4*basis.length*k);entries=Math.max(entries,basis.length);
[x,oldg,basis,budget]=encodeDecode(x,oldg,basis,cap);packed++;
const [d,j]=full(x);
if(t===0){x=up(d,j,[0n,0n,0n],1n,ring);
const rr=direct(ref,eref,wref,true);[ref,eref,wref]=[rr.x,rr.e,rr.W];
assert.ok(ref.every((v,i)=>mod(v,pow(target))===mod(x[i],pow(target))));assert.equal(rr.e,e);assert.equal(rr.e,0);assert.ok(rr.g.every((v,i)=>v===oldg[i]));comparisons+=8;
continue;}
const R=d.map(D=>D+10000n*pow(e));
const r=R.map(z=>val(z,p,cap)),s=j.map(z=>val(z,p,cap));
if(Math.max(...r)>=a)return {t,refusal:t+1,a,e,status:"val",checks,entries,maxPhysical};
const beta=Math.max(0,...r.map((v,i)=>v-2*s[i])),loss=Math.max(0,...r.map((v,i)=>2*(v-s[i])-beta)), base=a-loss;
if(base<=0 || cap-Math.max(...r)<k+1 || cap-loss<k+1)return {t,refusal:t+1,a,e,status:"budget",checks,entries,maxPhysical};
const bump=pow(beta);
let g=[],gd=[],gj=[];
for(let i=0;i<3;i++){
  const D=r[i],U=s[i],ru=R[i]/pow(D),ju=j[i]/pow(U),h=beta+2*U-D;
  assert.ok(h>=0);assert.equal(R[i]%pow(D),0n);assert.equal(j[i]%pow(U),0n);
  const unit=h<cap?pow(cap-h):11n;
  g.push(h>=cap?0n:mod(pow(h)*ju**2n*inverse(2n*ru,unit),ring));
  for(const [ord,arr] of [[2,gd],[1,gj]]){
   const shift=loss+beta+ord*(U-D);
   if(shift>=k+1){arr.push(0n);continue;}
   assert.ok(shift>=0);const need=k+1-shift,m=pow(need);
   assert.ok(cap-D>=need&&cap-U>=need);
   const ratio=mod(ju*inverse(ru,m),m);
   arr.push(mod(pow(shift)*(ord===1?ratio:-(ratio**2n)*inverse(2n,m)),gm));
  }
}
const tangent=axes.map(ax=>{const [dd,dj]=full(ax);return up(dd,dj,gd.map((v,i)=>mod(v*dd[i]+gj[i]*dj[i],gm)),pow(loss+beta),gm)});
const images=basis.map(col=>x.map((_,j)=>mod(tangent.reduce((a,z,i)=>a+z[j]*col[i],0n),gm)));
images.push(...tangent.map(c=>c.map(x=>mod(sm*x,gm))));
const C=Math.max(0,...r.map((v,i)=>v-beta+2*Math.max(0,v-s[i]))),depth=Math.min(cap,2*a-C);
if(depth<base)return {t,refusal:t+1,a,e,status:"quad",checks,entries,maxPhysical};
if(depth-base<=k)images.push(...axes.map(z=>z.map(v=>pow(depth-base)*v)));
const gain=base<cap&&images.every(c=>c.every(z=>z%p===0n))?1:0;
const newa=base+gain, contrastDepth=Math.min(cap,a+beta,newa);
if(newa<target||contrastDepth<target){
const V=pow(target+5), baseS=direct(x,e,target+8,false);
const deltas=[];
const source=[...basis,...axes.map(col=>col.map(v=>v*pow(k)))];
for(const g of source){
 const z=direct(x.map((v,i)=>v+pow(a)*g[i]),e,target+8,false);
 assert.equal(baseS.r.join(),z.r.join());assert.equal(baseS.s.join(),z.s.join());
 const d=[mod(z.x[3]-baseS.x[3],V),mod(z.g[0]-baseS.g[0],V)];
 assert.ok(d.every(v=>v%pow(target+1)===0n));
 deltas.push(d.map(v=>v/pow(target+1)));
}
let strongest=null;
for(let k=1;k<=4;k++){
 const M=pow(k), [l,j]=deltas[0],c=mod(l*inverse(j,M),M);
 const vals=deltas.map(([x,y])=>mod(x-c*y,M));
 if(vals.every(x=>x===0n)) strongest={k:k+target+1,c:String(c)};
}
const [l,j]=deltas[0],M=pow(4),C=mod(l*inverse(j,M),M);
const width=target+1+Math.min(...deltas.map(([x,y])=>val(mod(x-C*y,M),p,4)));

const NN=pow(target+1), M0=pow(target), xx=x.map(z=>mod(z,M0));
const [dsrc,jsrc]=full(xx), br=mod(10000n*pow(e),M0);
const gp=i=>p*mod(jsrc[i]**2n*inverse(2n*(br+dsrc[i]),M0),M0);
const g0=gp(0),g2=gp(2),h=inverse(2n,NN), k6=inverse(6n,NN);
const Y=[
 p*h*(dsrc[0]+jsrc[2]-jsrc[1])+2n*(g2-g0),
 p*h*(dsrc[1]+jsrc[0]-jsrc[2])+g0-g2,
 p*(k6*(dsrc[2]-dsrc[1])-h*jsrc[0]),
 p*(k6*(dsrc[0]-dsrc[2])-h*jsrc[1])+g0-g2,
 g0-g2
].map(v=>mod(v,NN));
const actual=direct(ref,eref,wref,false);
const A0=actual.x,A1=actual.g;
const Yref=[A0[0]-A1[1],A0[1]+2n*A1[1],A0[2]+A1[1],A0[3],A1[0]].map(v=>mod(v,NN));
assert.ok(Y.every((v,i)=>v===Yref[i]));
const delta23=deltas.map(([a,b])=>mod(a-23n*b,pow(4)));
assert.equal(Math.min(...delta23.map(v=>val(v,p,4))),2);
const Cw=pow(target+3);
assert.equal(mod(baseS.x[3]-23n*baseS.g[0],Cw),mod(A0[3]-23n*A1[0],Cw));
return {cap,target,a,e,basis:basis.map(x=>x.map(String)),deltas:deltas.map(x=>x.map(String)),delta23:delta23.map(String),strongest,fullCoeff:String(C),width,Y:Y.map(String),comboCenter:String(mod(A0[3]-23n*A1[0],Cw))};

const base=direct(x,e,a+k+6,false);
const aliases=basis.map(col=>{
 const alt=direct(x.map((v,i)=>v+pow(a)*col[i]),e,a+k+6,false);
 assert.equal(base.r.join(),alt.r.join());assert.equal(base.s.join(),alt.s.join());
 return alt.x.concat(alt.g).map((v,i)=> {const dx=mod(v-base.x.concat(base.g)[i],pow(target));assert.equal(dx%pow(target-1),0n);return Number(dx/pow(target-1));});
});
return {cap,k,target,t,refusal:t+1,a,e,r,s,beta,status:"target",newa,packed,comparisons,poles,budget,aliases,checks};}
basis=cols(images.map(c=>c.map(z=>mod(z/pow(gain),sm))));a=newa;e+=beta;x=up(d,j,g,bump,ring);oldg=[mod(g[0]-g[2],ring),mod(g[1]-g[2],ring)];poles+=Number(beta>0);
const rr=direct(ref,eref,wref,false),m=pow(target);
assert.equal(rr.e,e);assert.equal(rr.e-eref,beta);assert.ok(rr.x.concat(rr.g).every((v,i)=>mod(v,m)===mod(x.concat(oldg)[i],m)));comparisons+=8;
[ref,eref,wref]=[rr.x,rr.e,rr.W];
if([2050,2053,2062,2063,2075,2076,2095,2096,2108].includes(t+1))checks[t+1]={a,e,fields:x.map(y=>String(mod(y,pow(target)))),g:[mod(g[0]-g[2],pow(target)),mod(g[1]-g[2],pow(target))].map(String)};
}
return {t,a,e,status:"horizon",checks,entries,maxPhysical};
}


const results=[run(257,3,6),run(395,3,144)];
console.log(JSON.stringify(results,null,2));
