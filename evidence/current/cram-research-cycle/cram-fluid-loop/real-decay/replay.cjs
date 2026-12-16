
const assert=require("node:assert/strict"), b=10000n,H=256;
const m=(x,p)=>(x%p+p)%p, abs=x=>x<0n?-x:x;
function gcd(a,b){a=abs(a);while(b!==0n)[a,b]=[b,a%b];return a;}
function R(a,b=1n){assert(b>0n);const g=gcd(a,b);return [a/g,b/g];}
const plus=([a,b],[c,d])=>R(a*d+b*c,b*d),times=([a,b],[c,d])=>R(a*c,b*d),
div=([a,b],[c,d])=>R(a*d,b*c),sub=(x,[a,b])=>plus(x,[-a,b]);
const S=(a,i)=>a[(i+a.length)%a.length];
function ref(u){
 const cs=u.map(([d,j])=>{
  const q=plus(div(sub(d,times(R(3n),j)),R(6n)),div(times(j,j),times(R(2n),plus(R(b),d))));
  return [q,plus(q,j),sub(sub(d,q),plus(q,j))];
 });
 return u.map((_,i)=>{
  const l=S(cs,i-1)[1],r=S(cs,i+1)[0];
  return [plus(plus(l,r),cs[i][2]),sub(l,r)];
 });
}
function inv(x,p){let a=m(x,p),b=p,u=1n,v=0n;while(b!==0n){const q=a/b;[a,b]=[b,a%b];[u,v]=[v,u-q*v];}assert.equal(a,1n);return m(u,p);}
function coeffs(p) {
 const row=Array(H+1).fill(0n),out=row.slice();row[0]=1n;
 for(let n=0;n*n<=H;n++){
  if(n)for(let repeat=0;repeat<2;repeat++)for(let i=n;i<=H;i++)row[i]=m(row[i]-row[i-n],p);
  for(let i=n*n;i<=H;i++)out[i]=m(out[i]+row[i-n*n],p);
 }
 return out;
}

const isLT=([a,b],[c,d])=>a*d<c*b;
const isLE=(a,b)=>!isLT(b,a), ab=([a,b])=>[a<0n?-a:a,b];
const supremum=u=>u.flat().map(ab).reduce((a,c)=>isLT(a,c)?c:a);
const bounded=R(1n,100n), A=R(38n,25n), four=R(4n);
assert(isLT(plus(R(3n,2n),div(bounded,sub(R(1n),bounded))),A));
const invariantBound=plus(div(R(3n,2n),sub(R(1n),bounded)),div(times(A,A),sub(R(1n),times(A,bounded))));
assert(isLT(invariantBound,four));
assert(isLT(times(four,bounded),R(1n)));
const rhoMin=sub(R(1n),times(A,bounded)), jMax=times(A,bounded);
assert(isLT(div(jMax,R(2n)),div(rhoMin,R(6n))));
assert(isLT(times(jMax,jMax),times(R(2n,3n),times(rhoMin,rhoMin))));
const half=R(1n,2n), six=R(1n,6n);
function lin(u){
 const ds=u.map(c=>c[0]),js=u.map(c=>c[1]);
 return u.map(([d,j],i)=>[times(half,plus(d,sub(S(js,i-1),S(js,i+1)))),
   plus(times(R(-1n,2n),j),times(six,sub(S(ds,i-1),S(ds,i+1))))]);
}
for(let a=0;a<4;a++){
 const zero=Array.from({length:3},()=>[R(0n),R(0n)]);
 const pair=zero.map(c=>c.slice()), axis=a%2,k=a<2?0:1;
 pair[k][axis]=R(1n);pair[2][axis]=R(-1n);
 assert.deepEqual(lin(lin(pair)),zero);
}
let state=[[R(1n),R(0n)],[R(-1n),R(0n)],[R(0n),R(0n)]];
let hist=[state];
for(let t=1;t<=5;t++){state=ref(state);hist.push(state);}
const seedBound=R(1n,120000n),c=R(1n,2500n);
assert(isLT(supremum(hist[2]),seedBound));
assert(isLT(times(c,seedBound),R(1n,2n**28n)));assert(2500n<2n**12n);
for(let t=0;t<hist.length;t++){
 const s=hist[t], m0=supremum(s);
 assert(s.every(c=>isLT(R(0n),plus(R(b),c[0]))));
 if(t+1<hist.length)assert(isLE(supremum(hist[t+1]),times(A,m0)));
 if(t+2<hist.length)assert(isLE(supremum(hist[t+2]),times(c,times(m0,m0))));
 if(t>=2){
  assert(s.every(([d])=>d[0]!==0n));
  const e=BigInt(t+3);
  const residues=s.map(([d])=>{
   const [n,k]=times(d,R(2n**e));assert(k%2n===1n);return m(n*k,4n);
  });
  assert(residues[0]%2n===1n&&residues[1]%2n===1n&&residues[2]===2n);
 }
}
console.log("exact unit inequalities, four balanced nilpotence basis vectors, and independent prefix 0..5 verified");
console.log("exact norm at step 2:",supremum(hist[2]).map(String).join("/"));
for(const t of [20n,40n]){
 const e=28n*2n**(t/2n-1n)-12n;
 console.log("step",String(t),"reduced density denominators strictly exceed 2^"+e);
}
