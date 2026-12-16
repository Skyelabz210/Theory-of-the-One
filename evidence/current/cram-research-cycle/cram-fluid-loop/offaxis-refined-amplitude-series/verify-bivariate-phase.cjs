const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const run=(js,argv=[])=>{let out;vm.runInNewContext(js,{console:{log:x=>out=JSON.parse(x)},process:{argv}});return out;};
const read=p=>fs.readFileSync(require.resolve(p),'utf8');
const h=run(read('./bivariate-phase.cjs'));assert.deepEqual(h,JSON.parse(read('./bivariate-phase-receipt.json')));
const src=read('../offaxis-refined-amplitude-series/offaxis-amplitude.cjs');
const cut=src.indexOf('const cf=');
assert(cut>0);
const qs=run(src.slice(0,cut)+'console.log(JSON.stringify(Q.map(rr=>rr.map(u=>u.map(String)))));',['node','file','8']);
const M=193n**3n, mod=x=>(x%M+M)%M, z=BigInt(h.root), R=mod(z**2n+z**14n), A=mod(z+z**15n), D=128n*72n**4n;
let count=0;for(let j=0;j<2;j++)for(let k=0;k<=8;k++){
 const [a,b,c,d]=qs[j][k].map(BigInt);
 assert.equal(mod(a+b*R+c*A+d*R*A),mod(BigInt(h.diag[j][k])*D**BigInt(k)*(-64n*(j===0?18n:2n))));
 count++;
}
console.log(JSON.stringify({checks:count}));
