'use strict';
const assert = require('node:assert/strict');
const mod = (n,m) => ((n%m)+m)%m;
function pow(n,e,m) {
  let a=mod(n,m), b=1n;
  for(let k=BigInt(e);k;k>>=1n){if(k&1n)b=b*a%m;a=a*a%m}
  return b;
}
const squares = new Set(Array.from({length:8},(_,i)=>mod(BigInt((i+1)**2),17n)));
const chi = n => {const a=mod(n,17n);return a===0n?0n:squares.has(a)?1n:-1n};
const weight = (n,induced) => induced && mod(n,2n)===0n ? 0n : chi(n);
const scalar = (n,e,m,induced) => mod(weight(n,induced)*pow(n,e,m),m);
function route(n) {
  const r=mod(n,30030n), s=mod(n,17n);
  return mod(r+8n*mod(15n*(s-r),17n),34n);
}
function read(n,e,m,w,induced) {
  let R=route(n), c=weight(R,induced);
  return c===0n?0n:mod(c*pow(mod(n,w),e,m),m);
}
let count=0;
for(const [e,m,w,induced] of [[2,8n,2n,true],[2,16n,8n,true],[34,17n**3n,17n**2n,false],[34,17n**4n,17n**3n,true]]) {
  const period=m%17n===0n?2n*m:17n*m;
  for(let n=-period/2n;n < (period+1n)/2n;n++){
    assert.equal(read(n,e,m,w,induced),scalar(n,e,m,induced)); count++;
  }
}
const cases=[
  [18n,52n,2,8n,2n,false], // even cells unmasked
  [1n,69n,2,16n,4n,true],  // parity lift one bit short
  [1n,579n,34,17n**4n,17n**2n,true], // odd-prime lift one digit short
  [1n,579n,2,17n**3n,17n**2n,true], // square lacks the p=17 bonus
  [18n,510528n,2,8n,2n,false],  // also same full primary tray
  [1n,1021021n,2,16n,4n,true],
  [1n,1n+30030n*17n**2n,34,17n**4n,17n**2n,true],
  [1n,1n+30030n*17n**2n,2,17n**3n,17n**2n,true],
];
const distinct=cases.map(([x,y,e,m,w,induced],i)=>{
  if(i>=4) assert.equal(mod(x,30030n),mod(y,30030n));
  assert.equal(route(x),route(y));assert.equal(mod(x,w),mod(y,w));
  const a=scalar(x,e,m,induced),b=scalar(y,e,m,induced);
  assert.notEqual(a,b);
  return [x,y,a,b].map(String);
});
assert.equal(scalar(18n,2,8n,true),scalar(52n,2,8n,true));
let moments=[0n,0n];
for(let a=1n;a<=17n;a++)moments[0]+=chi(a)*a*a;
for(let a=1n;a<=34n;a++)moments[1]+=weight(a,true)*a*a;
assert.deepEqual(moments,[136n,-272n]);
console.log(JSON.stringify({count,distinct,moments:moments.map(String)}));
