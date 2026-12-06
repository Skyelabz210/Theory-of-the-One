'use strict';
const assert=require('node:assert/strict');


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
const [d,j]=full(x);
if(t===0){x=up(d,j,[0n,0n,0n],1n,ring);continue;}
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
if(newa<target||contrastDepth<target)return {t,refusal:t+1,a,e,status:"target",newa,checks,entries,maxPhysical};
basis=cols(images.map(c=>c.map(z=>mod(z/pow(gain),sm))));a=newa;e+=beta;x=up(d,j,g,bump,ring);
if([2050,2053,2062,2063,2064,2065,2100].includes(t+1))checks[t+1]={a,e,fields:x.map(y=>String(mod(y,pow(target)))),g:[mod(g[0]-g[2],pow(target)),mod(g[1]-g[2],pow(target))].map(String)};
}
return {t,a,e,status:"horizon",checks,entries,maxPhysical};
}

for(const [cap,target] of [[252,6],[390,144]]){
 const variants=[[0,4],[0,3],[1,4],[1,3]].map(([extra,shape])=>{
  const result=run(cap+extra,shape,target);
  assert.equal(result.refusal,extra===0?2063:2076);
  return {extra,shape,...result};
 });
 console.log(JSON.stringify({cap,target,variants}));
}

