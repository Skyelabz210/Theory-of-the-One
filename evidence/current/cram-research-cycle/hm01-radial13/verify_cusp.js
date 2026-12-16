"use strict";
const M = 1560;
const mod = n => (n % M + M) % M;
const empty = () => Array(M).fill(0n);
const same = (a, b) => a.length === b.length && a.every((v, i) => v === b[i]);
function div(p, q) {
  p = p.slice();
  const n = q.length - 1;
  if (q[n] !== 1n) throw Error("divisor not monic");
  const quotient = Array(Math.max(0, p.length - n)).fill(0n);
  for (let i = p.length - 1; i >= n; i--) {
    const c = p[i]; quotient[i - n] = c;
    if (c !== 0n) for (let j = 0; j <= n; j++) p[i - n + j] -= c*q[j];
  }
  return [quotient, p.slice(0,n)];
}
const memo = new Map();
function phi(d) {
  if (memo.has(d)) return memo.get(d);
  let p = Array(d + 1).fill(0n); p[0] = -1n; p[d] = 1n;
  for (let a = 1; a < d; a++) if (d % a === 0) {
    const [quo, rem] = div(p, phi(a));
    if (rem.some(Boolean)) throw Error("nonexact cyclotomic division");
    p = quo;
  }
  memo.set(d,p); return p;
}
function rem(a) { return div(a,phi(M))[1]; }
function mask(i,a) {
  const pos = i ? [7,13,17,23] : [1,11,19,29];
  let r = a % 60; return pos.includes(r)?1:pos.includes(60-r)?-1:0;
}
function packet(i,e,L) {
  const u=mod(60*e), d=i?11:-1, a=empty(); let prod=empty(); prod[0]=1n;
  for(let n=0;n<L/2;n++) {
    const shift=(n+1-i)*(n+2-i)/2*u+d*e;
    for(let k=0;k<M;k++) a[mod(k+shift)] -= 2n*prod[k];
    prod=prod.map((v,k)=>v+prod[mod(k-(n+1)*u)]);
  }
  return a;
}
function moment1560(i, e) {
  const a=empty();
  for(let n=1;n<=780;n++) a[mod(-e*n*n)] += BigInt(mask(i,n)*(780-2*n));
  return a;
}
const sums=[empty(),empty()];
for(let j=0;j<13;j++) for(let i=0;i<2;i++) {
  const e=13+120*j, a=packet(i,e,j?26:2);
  if(!same(rem(a.map(v=>1560n*v)),rem(moment1560(i,e)))) throw Error(`cusp mismatch ${i},${j}`);
  for(let k=0;k<M;k++) sums[i][k]+=a[k];
}
for(let i=0;i<2;i++) {
  const sign=i?1n:-1n;
  if(!same(rem(sums[i].map(v=>1560n*v)),rem(moment1560(1-i,169*13).map(v=>13n*sign*v)))) throw Error("signed swap mismatch");
  const out=empty(); out[mod((i?-49:-1)*13)]=i?26n:-26n;
  if(!same(rem(sums[i]),rem(out))) throw Error("endpoint mismatch");
  if(rem(out).every(v=>v===0n)) throw Error("a zero endpoint cannot detect a sign");
}
console.log("PASS: 26 cusp equalities, signed swap, two nonzero simplified limits.");
