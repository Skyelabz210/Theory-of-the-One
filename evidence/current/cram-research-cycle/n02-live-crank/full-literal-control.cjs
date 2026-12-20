"use strict";
const assert = require("node:assert/strict");
// Direct ordinary-crank sectors. No product or shadow data enters this producer.
const D = 4267, zero = () => Array(D + 1).fill(0n);
const raw = zero(), smaller = zero(), ones = zero();
raw[0] = smaller[0] = ones[0] = 1n;
for (let k=2; k<=D; ++k) {
  const sign = k%2 ? -1n : 1n;
  for (let n=k; n<=D; ++n) {
    const exactlyK = smaller[n-k];
    smaller[n] += exactlyK;
    raw[n] += sign*exactlyK;
  }
}
for (let k=2; k<=D; ++k)
  for (let n=k; n<=D; ++n) ones[n] -= ones[n-k];
for (let u=1; u<=D; ++u) {
  if (u>1) {
    for (let n=D; n>=u; --n) ones[n] += ones[n-u];
    for (let n=u; n<=D; ++n) ones[n] += ones[n-u];
  }
  const sign = u%2 ? -1n : 1n;
  for (let n=u; n<=D; ++n) raw[n] += sign*ones[n-u];
}
// Independent pentagonal kernel and signed-square coefficient oracle.
const terms = [[0,1n]];
for (let k=1;;++k) {
  const a=k*(3*k-1)/2, b=k*(3*k+1)/2, s=k%2?-1n:1n;
  if (a>D) break;
  terms.push([a,s]);
  if (b<=D) terms.push([b,s]);
}
function euler(a) {
  const out = zero();
  for (const [k,s] of terms) for (let n=k;n<=D;++n) out[n] += s*a[n-k];
  return out;
}
const wrong = euler(euler(raw));
assert.equal(raw[1], -1n);
raw[1] -= 2n;
const weighted = euler(euler(raw)), unary = zero();
for(let k=-D;k<=D;++k) {
  const h=6*k+1, n=(h*h-1)/24;
  if(n<=D) unary[n]=BigInt(h);
}
assert.deepEqual(weighted, unary);
// Same observable through the proved product, compared before mode projection.
const oddSquared = zero();
oddSquared[0] = 1n;
for (let k=1;k<=D;k+=2)
  for (let rep=0;rep<2;++rep)
    for (let n=D;n>=k;--n) oddSquared[n] -= oddSquared[n-k];
assert.deepEqual(euler(oddSquared), raw);
assert.deepEqual(wrong.slice(1,4),[-3n,3n,-2n]);
assert.deepEqual(weighted.slice(1,4),[-5n,7n,0n]);
assert.equal(weighted[4240],319n);
assert.equal(weighted.filter(Boolean).length,107);
console.log("PASS 4268 literal-rule crank coefficients against the corrected product");
console.log("PASS all 4268 weighted degrees against signed squares; 107 nonzero");
console.log("CONTROL omitted singleton: degrees 1..3 = -3,3,-2 instead of -5,7,0; mode projection omits degree 3");

const {createHash} = require("node:crypto");
const receipt = require("./receipts/live.json");
const basis = [2n,3n,5n,7n,11n,13n];
const packet = Array.from({length:321}, (_,m) => {
  const sq=m*m, value=sq%24===1 ? 4n*weighted[(sq-1)/24] : 0n;
  return [m,basis.map(p=>Number((value%p+p)%p))];
});
assert.equal(createHash("sha256").update(JSON.stringify(packet)).digest("hex"), receipt.packet_sha256);
console.log("PASS independent literal-rule 1926 residue values reproduce the live packet hash");
