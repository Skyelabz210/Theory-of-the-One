'use strict';
const assert=require('node:assert/strict');
'use strict';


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
function step(state,p){
  let {x,e,w}=state;
  const [d,j]=full(x);
  const rho=d.map(v=>v+10000n*p**BigInt(e));
  const r=rho.map(v=>val(v,p,w)),s=j.map(v=>val(v,p,w));
  assert.ok(r.every(v=>v<w));
  const beta=Math.max(0,...r.map((v,i)=>v-2*s[i]));
  // Conservative density/momentum error budget, deliberately not the shape chart.
  const loss=Math.max(0,...r.map(v=>2*v-beta));
  assert.ok(w>loss);
  w-=loss;
  const m=p**BigInt(w), B=p**BigInt(beta), h=inverse(2n,m), h6=inverse(6n,m);
  const g=rho.map((R,i)=>{
    const a=p**BigInt(r[i]), J=B*j[i]*j[i];
    assert.equal(J%a,0n);
    return mod(J/a*inverse(2n*(R/a),m),m);
  });
  x=[0,1,0,1].map((i,k)=>{
    const l=(i+2)%3,q=(i+1)%3;
    const z=k<2 ? B*h*(d[i]+j[l]-j[q])+g[l]+g[q]-2n*g[i]
                : B*(h6*(d[l]-d[q])-h*j[i])+g[l]-g[q];
    return mod(z,m);
  });
  return {x,e:e+beta,w,beta};
}



class Factored {
  constructor(p,cap,target){
    Object.assign(this,{p,cap,target,t:0,e:0,w:cap,k:cap,a:1n,X:1n,J:0n});
  }
  pow(k){return this.p**BigInt(k)}
  fields(m){
    const x=mod(this.a*this.X,m), j=mod(this.a*this.J,m);
    return [mod(2n*x,m),mod(-x,m),0n,j];
  }
  plan(){
    if(this.t===0)return {r:0,initial:true,w1:this.w,k1:this.k};
    const {p,k,w,X,J,e,a}=this, N=this.pow(k);
    assert.ok(e+w>=k);
    const L=this.pow(Math.max(0,k-e));
    const lambda=L===1n?0n:this.pow(e)*mod(10000n*inverse(a,L),L);
    const R=mod(lambda-X,N);
    const r=val(R,p,k);
    if(r===k)return {r,R,reason:'valuation unresolved'};
    if(r && J%p===0n)return {r,R,reason:'nonunit momentum at density pole'};
    const w1=r?Math.min(w,k-r):w;
    const k1=k;
    return {r,R,w1,k1,reason:w1<this.target?'target below capacity gate':null};
  }
  advance(){
    const q=this.plan();if(q.reason)return q;
    const {r,R,w1,k1}=q, {a,X,J}=this;
    if(q.initial){this.X=inverse(2n,this.pow(this.k));this.J=this.X;this.t++;return {...q,g:0n};}
    if(r===0){
      const N=this.pow(this.k), h=inverse(2n,N), F=mod(J*J*inverse(2n*R,N),N);
      const S=mod(h*(X-J),N);
      this.X=mod(S+F,N);this.J=mod(S-F,N);this.t++;
      return {...q,g:mod(a*F,this.pow(w1))};
    }
    const M=this.pow(w1), B=this.pow(r), N=this.pow(k1), L=this.pow(k1-r);
    const F=mod(inverse(2n,L)*B*(X-J)+J*J*inverse(2n*(R/B),L),L);
    const invF=inverse(F,L);
    const g=mod(a*J*J*inverse(2n*(R/B),M),M);
    this.a=mod(a*F,M);this.X=1n;this.J=mod(-1n+B*mod((X-J)*invF,L),N);
    const newE=this.e+r;
    this.e=newE;this.w=w1;this.k=k1;this.t++;
    return {...q,g};
  }
}
function refFlux(q,p,beta,m){
  const [d,j]=full(q.x), R=10000n*p**BigInt(q.e)+d[1];
  const r=val(R,p,q.w), factor=p**BigInt(r), num=p**BigInt(beta)*j[1]**2n;
  assert.equal(num%factor,0n);
  return mod(num/factor*inverse(2n*(R/factor),m),m);
}



const p=11n, pow=n=>p**BigInt(n);
function conv(a,b,L,m=0n) {
 const c=Array(L).fill(0n);
 for(let i=0;i<a.length&&i<L;i++) if(a[i]) for(let j=0;j<b.length&&i+j<L;j++) if(b[j]) c[i+j]+=a[i]*b[j];
 return m?c.map(z=>mod(z,m)):c;
}
function homPhi(a,b) {
 const L=2*Math.max(a.length,b.length)-1;
 const aa=conv(a,a,L),ab=conv(a,b,L),bb=conv(b,b,L);
 return [aa.map((z,i)=>z-ab[i]-bb[i]),aa.map((z,i)=>z-ab[i]+bb[i])];
}
const [A,B]=homPhi(...homPhi(...homPhi([0n,1n],[1n])));
function phaseMap(K) {
 const M=K-1, L=M+1, ring=pow(M);
 const a=Array.from({length:L},(_,i)=>mod(i===0?(A[0]/p):(A[i]??0n)*pow(i-1),ring));
 assert.equal(A[0]%p,0n);
 const b=Array.from({length:L},(_,i)=>mod((B[i]??0n)*pow(i),ring));
 const bb=[inverse(b[0],ring)];
 for(let i=1;i<L;i++) {
   let x=0n;
   for(let k=1;k<=i;k++)x+=b[k]*bb[i-k];
   bb.push(mod(-bb[0]*x,ring));
 }
 const f=conv(a,bb,L,ring), ladder=[f];
 assert.equal(f[0]%p,mod(-inverse(7n,p),p));assert.equal(f[1]%p,1n);
 function compose(a,b) {
   let c=Array(L).fill(0n);
   for(let i=L-1;i>=0;i--){
      c=conv(c,b,L,ring);c[0]=mod(c[0]+a[i],ring);
   }
   for(let i=2;i<L;i++)assert.equal(c[i]%pow(i-1),0n);
   return c;
 }
 for(let t=2n;t<ring;t*=2n)ladder.push(compose(ladder.at(-1),ladder.at(-1)));
 function get(y,n) {
   n=mod(n,ring);
   let i=0;
   while(n) {
      if(n&1n){
         let z=0n;
         for(let k=L-1;k>=0;k--)z=mod(z*y+ladder[i][k],ring);
         y=z;
      }
      n>>=1n;i++;
   }
   return y;
 }
 function derivative(y,n) {
   n=mod(n,ring);let i=0,d=1n;
   while(n){
     if(n&1n){
       let value=0n, deriv=0n;
       for(let k=L-1;k>=0;k--){deriv=mod(deriv*y+value,ring);value=mod(value*y+ladder[i][k],ring);}
       y=value;d=mod(d*deriv,ring);
     }
     n>>=1n;i++;
   }
   return d;
 }
 function fix(n) {
   n=mod(n,ring);let c=Array(L).fill(0n),i=0;c[1]=1n;
   while(n){if(n&1n)c=compose(ladder[i],c);n>>=1n;i++;}
   return y=>{let z=0n;for(let k=L-1;k>=0;k--) z=mod(z*y+c[k],ring);return z;};
 }
 return {get,fix,ring,coeffSlots:ladder.length*L,coeffDigits:M,levels:ladder.length};
}
function next(u,v,M){
 const D=mod(v-u,M),F=mod((u-1n)*D-1n,M),I=inverse(F,M);
 return [mod(1n+2n*I,M),mod(2n*v*D*I,M),D,F];
}


function setup(K,maxR){
  const M=pow(K),clock=phaseMap(K);let u=1n,v=mod(20000n,M),e=0,t=1;
  while(!(e>=K&&u%p===0n)){
    const [a,b,d]=next(u,v,M);const r=val(d,p,K);assert.ok(r<K);e+=r;u=a;v=b;t++;
  }
  assert.equal(v,0n);
  const y=u/p;
  let n=0n;const rows=[];
  for(let r=1;r<=maxR;r++){
    const s=pow(r-1);
    if(r>1){
      const ar=Array.from({length:11},(_,i)=>n+BigInt(i)*pow(r-2)).filter(i=>clock.get(y,i)%s===0n);
      assert.equal(ar.length,1);n=ar[0];
    }
    const yy=clock.get(y,n); assert.equal(yy%s,0n);
    rows.push({r,n,s,input:BigInt(t)+3n*n,unit:mod(-yy/s,pow(4))});
  }
  return {y,t,e,rows,clock};
}

const K=Number(process.argv[2]??17), M=pow(K), m=pow(4), S=setup(K,13);
assert.ok(K>=16&&K<=18);
const inv=x=>inverse(mod(x,m),m);
const fmod=(u,D,r)=>mod(((u-1n)*D-1n)*inv(2n*(D/pow(r))),m);
let jb=inv(2n), bootu=1n,bootv=mod(20000n,M);
for(let t=1;t<S.t;t++){
 const [a,b,D]=next(bootu,bootv,M),r=val(D,p,K);
 jb=mod(jb*fmod(bootu,D,r),m);[bootu,bootv]=[a,b];
}
assert.equal(bootu,p*S.y);assert.equal(bootv,0n);
const classes=[{offs:0n,stride:1n,period:1331n,r:0,i:1},{offs:0n,stride:1n,period:1331n,r:0,i:2},
 ...S.rows.slice(0,12).map(({n,s,r},j)=>{
 const b=S.rows[j+1].n; assert.equal((b-n)%s,0n);
 return {offs:n,stride:s,period:14641n,r,i:0,skip:mod((b-n)/s,p)};
 })];
const modPower=(a,b)=>{let z=1n;while(b){if(b&1n)z=mod(z*a,m);a=mod(a*a,m);b>>=1n;}return z};
let sampled=0n;
let groups=0n,represented=0n;
function factorAt(c,i){
 let u=p*S.clock.get(S.y,c.offs+c.stride*i);
 for(let j=0;j<c.i;j++)u=next(u,0n,M)[0];
 const D=mod(-u,M);
 assert.equal(D%pow(c.r),0n);
 if(D%pow(c.r+1)===0n)return 0n;
 sampled++;
 return fmod(u,D,c.r);
}
function strand(c,l,k,spacing){
 if(!k || (c.r>0 && l%p===c.skip))return 1n;
 const a=factorAt(c,l);
 assert.notEqual(a,0n);
 groups++;represented+=k;
 if(k===1n)return a;
 const b=factorAt(c,l+spacing);
 assert.notEqual(b,0n);
 const diff=mod(b-a,m);assert.equal(diff%(p*p),0n);
 return mod(modPower(a,k)*(1n+diff*inv(a)*(k*(k-1n)/2n)),m);
}
function mulSpan(c,l,h){
 const spacing=c.r===0?p:p*p;
 let prod=1n;
 for(let i=l;i<h&&i<l+spacing;i++){
   const k=(h-1n-i)/spacing+1n;
   prod=mod(prod*strand(c,i,k,spacing),m);
 }
 return prod;
}
function singletonSpan(c,l,h){
 let prod=1n;
 for(let i=l;i<h;i++){const f=factorAt(c,i);if(f)prod=mod(prod*f,m);}
 return prod;
}
// Predeclared adversarial spans cross sample, skip, and period boundaries.
let spanChecks=0;
for(const c of classes)for(const [l,h] of [[0n,0n],[0n,1n],[1n,277n],[c.period-83n,c.period+191n],[c.period+53n,c.period+417n]]){
 assert.equal(mulSpan(c,l,h),singletonSpan(c,l,h));spanChecks++;
}
sampled=0n;groups=0n;represented=0n;
const zeroProd=classes.slice(0,2).map(c=>mulSpan(c,0n,c.period));
assert.deepEqual(zeroProd,[7825n,2786n]);
const compileSamples=sampled, compileGroups=groups, compileRepresented=represented;
function classRead(c,T){
 const n=T-BigInt(S.t+c.i)-3n*c.offs,d=3n*c.stride,N=n>0n?(n+d-1n)/d:0n;
 const q=N/c.period,h=N%c.period;
 const omitted=c.r===0||N<=c.skip?0n:1n+(N-1n-c.skip)/p;
 const per=c.r===0?zeroProd[c.i-1]:m-1n;
 let part;
 if(h<=c.period-h)part=mulSpan(c,0n,h);
 else part=mod(per*inv(mulSpan(c,h,c.period)),m);
 return {admitted:N-omitted,mul:mod(modPower(per,q)*part,m),periodProduct:per,r:c.r,i:c.i};
}
function readJ(T,maxDepth=12){
 assert.ok(T>=BigInt(S.t));
 let j=jb,total=0n,scale=BigInt(S.e);const details=[];
 for(const c of classes){
   if(c.r>maxDepth)continue;
   const row=classRead(c,T);
   total+=row.admitted;scale+=BigInt(c.r)*row.admitted;j=mod(j*row.mul,m);details.push(row);
 }
 if(total!==T-BigInt(S.t))throw new RangeError('unaccounted earlier depth');
 return {j,scale,details};
}
function readPressure(T){
 const n=(T-BigInt(S.t))/3n,i=Number((T-BigInt(S.t))%3n);
 let u=p*S.clock.get(S.y,n);
 for(let k=0;k<i;k++)u=next(u,0n,M)[0];
 const [a,,D,F]=next(u,0n,M),r=val(D,p,K);
 assert.ok(r<=12);
 const unit=mod(D/pow(r),m),before=sampled,bg=groups,br=represented,result=readJ(T),g=mod(result.j*inv(2n*unit),m),j1=mod(g*F,m),x1=mod(a*j1,m);
 return {T,r,unit,g,j1,x1,j:result.j,scale:result.scale,samples:sampled-before,groups:groups-bg,represented:represented-br,details:result.details};
}
const ref=new Factored(p,13,4);ref.advance();
const checkpoints=new Set([51,55,71,104,257,1556,21521,49999,50000]);
for(let t=1;t<=50000;t++){
 const z=ref.advance();assert.ok(!z.reason);
 if(checkpoints.has(t)){
  const c=readPressure(BigInt(t));assert.equal(c.r,z.r);assert.equal(c.g,mod(z.g,m));assert.equal(c.scale+BigInt(c.r),BigInt(ref.e));
  assert.deepEqual([mod(2n*c.x1,m),mod(-c.x1,m),0n,c.j1],ref.fields(m));
 }
}
const controlSamples=sampled-compileSamples;
const targets=[416828n,3798899n,9113582n,301421147n,301421148n,1587574433n,1587574434n,468461217251n,468461217252n];
const results=targets.map(readPressure);
assert.equal(results[7].r,12);assert.equal(results[7].unit,7379n);
assert.throws(()=>readJ(targets[8],11),/unaccounted earlier depth/);
const out={bootstrap:{K,input:S.t,e:S.e,j:jb,y:S.y,clockSlots:S.clock.coeffSlots},retainedPrefixSlots:0,retainedInverseSlots:0,classes:classes.length,spanChecks,compileSamples,compileGroups,compileRepresented,controlSamples,checkpoints:[...checkpoints],results};
console.log(JSON.stringify(out,(_,v)=>typeof v==='bigint'?v.toString():v,2));
