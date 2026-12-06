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

 const derivNamed=(o)=>{
  const [ds,js]=full(o.x), ps=o.g;
  return [...ds,...js,...ps,ps[0]-ps[1],ds[0]+ds[1]*7n,js[0]*1n+js[1]];
 };
 const tail=axes.map(b=>b.map(v=>v*pow(k)));
 const start=direct(x,e,a+k+7,false);
 const alt=[...basis,...tail].map(b=>direct(x.map((v,i)=>v+pow(a)*b[i]),e,a+k+7,false));
 const residual=alt.map(o=>derivNamed(o).map((v,i)=>val(v-derivNamed(start)[i],p,a+k+2)));

 const P=pow(a), m=pow(a+1), digit=pow(a-1);
 const gA=(o)=>o.x.concat(o.g);
 const anch=gA(start), rank=[1n,-2n,-1n,0n,0n,1n];
 const checkZ=(Y)=>[Y[0]-Y[5],Y[1]+2n*Y[5],Y[2]+Y[5],Y[3],Y[4]].map(v=>mod(v,m));
 const fixedZ=checkZ(anch);
 const qW=pow(a), bW=mod(10000n*pow(e),qW);
 const dw=d.map(x=>mod(x,qW)), jw=j.map(x=>mod(x,qW));
 const unitPressure=i=>mod(jw[i]**2n*inverse(2n*(dw[i]+bW),qW),qW);
 const C02=mod(11n*(unitPressure(0)-unitPressure(2)),m);
 const inv2=inverse(2n,qW), inv6=inverse(6n,qW);
 const produce=[
  11n*mod((dw[0]+jw[2]-jw[1])*inv2,qW)-2n*C02,
  11n*mod((dw[1]+jw[0]-jw[2])*inv2,qW)+C02,
  11n*mod((dw[2]-dw[1])*inv6-jw[0]*inv2,qW),
  11n*mod((dw[0]-dw[2])*inv6-jw[1]*inv2,qW)+C02,
  C02
 ].map(v=>mod(v,m));
 assert.equal(produce.join(),fixedZ.join());

 const exactCoeffs=new Set();
 for(let i=0;i<121;i++){
    const o=direct(x.map((v,j)=>v+P*BigInt(i)*basis[0][j]),e,a+k+7,false), Y=gA(o);
    assert.equal(o.r.join(),start.r.join());assert.equal(o.s.join(),start.s.join());
    assert.equal(checkZ(Y).join(),fixedZ.join());
    const g=mod(Y[5]-anch[5],m); assert.equal(g%digit,0n);
    assert.equal(Y.every((v,j)=>mod(v-anch[j]-rank[j]*g,m)===0n),true);
    exactCoeffs.add(String(g/digit));
 }
 assert.equal(exactCoeffs.size,121);

 const scaled=11n**BigInt(a+1), L=pow(5);
 const dy=alt.map(o=>{const b=derivNamed(o), A=derivNamed(start);assert.ok((b[4]-A[4])%scaled===0n&&(b[6]-A[6])%scaled===0n);return [(b[4]-A[4])/scaled,(b[6]-A[6])/scaled]});
 const ratio=mod(dy[0][0]*inverse(dy[0][1],L),pow(2)); assert.equal(ratio,23n);
 const cancel=dy.map(([x,y])=>val(x-ratio*y,p,5)+a+1);
 const aa=direct(start.x,e+1,a+k+3,false);
 const bb=direct(alt[0].x,e+1,a+k+3,false);
 const nextDiff=aa.x.concat(aa.g).map((x,i)=>val(x-bb.x.concat(bb.g)[i],p,a+k));

 const fastM=pow(a+2), outM=pow(a+3);
 const G=i=>mod(j[i]**2n*inverse(2n*R[i],fastM),fastM);
 const cj=mod(11n*((d[0]-d[2])*inverse(6n,fastM)-j[1]*inverse(2n,fastM)+(1n-ratio)*(G(0)-G(2))),outM);
 assert.equal(cj,mod(anch[3]-ratio*anch[4],outM));
 assert.equal(Math.min(...cancel),a+3);
 const readWidths=Array.from({length:residual[0].length},(_,i)=>Math.min(...residual.map(row=>row[i])));
 // Use only the five certified reads from the received width-w packet;
 // no next-state pressure, pole pressure, or referee data enters these.
 const shear=(o,m)=>{const [d,j]=full(o.x),b=10000n*pow(o.e);assert.ok(d.every(x=>(b+x)%p!==0n));return mod(j[0]*inverse(b+d[0],m)-j[2]*inverse(b+d[2],m),m);};
 const m0=pow(a-1), m1=pow(a), m2=pow(a+1);
 const pole=11n*jw[1]**2n; assert.equal(pole%11n,0n);assert.equal((dw[1]+bW)%11n,0n);
 const g1=mod(jw[1]**2n*inverse(2n*((dw[1]+bW)/11n),m0),m0);
 const C12=mod(g1-11n*unitPressure(2),m0);
 const cand=produce.slice(0,4).map((v,i)=>mod(v+rank[i]*C12,m1));
 const q=p, M=pow(a), N=pow(a+1);
 const rep=produce.slice(0,4).map((v,i)=>mod(v+rank[i]*C12,N));
 const Q=o=>direct(o.x,o.e,o.W,false);
 const run3=in2109=>{const z=[in2109];for(let k=0;k<4;k++)z.push(Q(z.at(-1)));
   assert.deepEqual(z.slice(1).map(o=>o.r.join()),["0,0,0","0,0,0","1,1,1","0,0,0"]);
   return z;};
 const vel=(o,h,m)=>{
  const [d,j]=full(o.x),rho=d.map(v=>v+10000n*pow(o.e)),f=pow(h);
  assert.ok(rho.every(v=>val(v,p,o.W)===h));
  return j.map((t,i)=>mod(t*inverse(rho[i]/f,m),m));
 };
 const obs=(z,ms)=>{
  const u=vel(z[2],1,ms[0]),v=vel(z[3],0,ms[1]),w=vel(z[4],0,ms[1]);
  return [mod(u[0]-u[2],ms[0]),mod(v[0]-v[2],ms[1]),mod(2n*v[0]-v[1]-v[2],ms[1]),mod(z[3].x[1],ms[1]),w[2],mod(z[3].g[1]-6n*z[3].g[0],ms[1])];
 };
 const zp=run3({x:rep,e:e+1,W:a+1}),p0=obs(zp,[M,M]), widths=[m0,m0,M,M,M,M],next=[M,M,N,N,N,N], forecast=p0.map((v,i)=>mod(v,widths[i]));
 assert.equal(zp[3].W,a);
 const jac=(o,direction,m,depth,beta)=>{
  const [d,j]=full(o.x),rho=d.map(z=>z+10000n*pow(o.e)),[dd,dj]=full(direction),f=pow(depth);
  assert.ok(dd.every(x=>x%f===0n));
  const norm=rho.map(y=>y/f);
  const gg=norm.map((z,i)=>mod(j[i]*dj[i]*inverse(z,m)-j[i]**2n*(dd[i]/f)*inverse(2n*z*z,m),m));
  return [up(dd,dj,gg,pow(beta),m),gg];
 };
 const velJac=(o,direction,h)=>{
  const [d,j]=full(o.x),rho=d.map(z=>z+10000n*pow(o.e)),[dd,dj]=full(direction),f=pow(h),n=rho.map(z=>z/f);
  assert.ok(dd.every(z=>z%f===0n));
  return n.map((z,i)=>mod(dj[i]*inverse(z,p)-j[i]*(dd[i]/f)*inverse(z*z,p),p));
 };
 const b=[1n,-2n,-1n,0n];
 const [d1]=jac(zp[0],b,121n,0,0),[d2]=jac(zp[1],d1,121n,0,0),[d3,g3]=jac(zp[2],d2,p,1,1),[d4]=jac(zp[3],d3,p,0,0);
 const v2=velJac(zp[2],d2,1),v3=velJac(zp[3],d3,0),v4=velJac(zp[4],d4,0);
 assert.deepEqual(d1.map(String),["61","120","62","0"]);assert.deepEqual(d2.map(String),["88","66","32","0"]);
 assert.deepEqual([g3,d3,d4,v2,v3,v4].map(z=>z.join()),["6,0,5","4,0,5,1","2,7,10,9","7,0,4","6,10,2","9,10,0"]);
 const check=o=>{const z=run3(o); return obs(z,[N,N]);};
 const reference=check(direct(ref,eref,wref,false));assert.deepEqual(reference.map((v,i)=>mod(v,widths[i])),forecast);
 const sets=forecast.map(()=>new Set()),z0=check(start),z1=check(alt[0]);
 for(const o of [...Array.from({length:121},(_,i)=>direct(x.map((v,j)=>v+P*BigInt(i)*basis[0][j]),e,a+k+9,false)),...alt]){
  const y=check(o);assert.deepEqual(y.map((v,i)=>mod(v,widths[i])),forecast);
  y.forEach((v,i)=>sets[i].add(String(mod(v,next[i]))));
 }
 const delta=z0.map((v,i)=>mod((z1[i]-v)/widths[i],p));
 assert.deepEqual(delta.map(String),["3","4","2","1","6","4"]);
 assert.deepEqual(sets.map(x=>x.size),[11,11,11,11,11,11]);

 const adverse=Array.from({length:11},(_,i)=>{
 const z=direct(ref,eref,wref,false),poleIn=run3(z)[2], a0=direct(poleIn.x,poleIn.e,poleIn.W,false);
 const perturb=BigInt(i)*pow(a-1);
 const inp=poleIn.x.map((v,j)=>v+([1n,-1n,0n,0n][j]*perturb));
 const a1=direct(inp,poleIn.e,poleIn.W,false), s0=vel(a0,0,M), s1=vel(a1,0,M);
 function diff(x,y){const v=mod(y-x,M), s=pow(a-2);assert.equal(v%s,0n);return String(v/s%p);}
 assert.deepEqual(a1.r,[1,1,1]);assert.equal(a1.e,a0.e);
 const physical=mod(s1[0]-s1[2],M);
 const cancel=([d0,d1,J0,J1])=>[d0+J0+2n*J1,d1-2n*J0-J1].map(x=>mod(x,M));
 assert.deepEqual(cancel(a0.x),cancel(a1.x));
 const pressure=o=>o.g[1]-6n*o.g[0];
 const row={i,pressure:diff(pressure(a0),pressure(a1)),field:a0.x.map((x,j)=>diff(x,a1.x[j])),velocity:s0.map((x,j)=>diff(x,s1[j])),shear:diff(s0[0]-s0[2],physical),density:d2.slice(0,2).map(String),pressureContrast:a0.g.map((x,j)=>diff(x,a1.g[j]))};
 return row;
 });
 assert.equal(new Set(adverse.map(x=>x.shear)).size,11); assert.equal(new Set(adverse.map(x=>x.pressure)).size,11);
 assert.equal(new Set(adverse.map(x=>x.field[1])).size,11);

 const mIn=run3(direct(ref,eref,wref,false))[2];
 const mo=direct(mIn.x,mIn.e,mIn.W,false);
 const mp=direct(mIn.x.map((x,i)=>i===2?x+32n*pow(a-1):x),mIn.e,mIn.W,false);
 const ps=o=>o.g.concat([o.g[1]-6n*o.g[0]]);
 const momentumOnly=ps(mo).map((x,i)=>{const delta=mod(ps(mp)[i]-x,M);assert.equal(delta%m0,0n);return String(delta/m0);});
 assert.deepEqual(momentumOnly,["2","3","2"]);
 return {cap,w:a,adverse,momentumOnly,widths:[a-1,a-1,a,a,a,a],forecast:forecast.map(String),differenceAtNextDigit:delta.map(String),distinct:sets.map(x=>x.size),exactTestedPerProfile:121+alt.length,derivatives:[d1,d2,g3,d3,d4,v2,v3,v4].map(z=>z.map(String))};

}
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

