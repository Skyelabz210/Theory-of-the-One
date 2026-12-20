const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=p=>fs.readFileSync(require.resolve(p),'utf8');
const run=(js)=>{let out;vm.runInNewContext(js,{console:{log:x=>out=JSON.parse(x)},process:{argv:[],env:{}}});return out;};
const w=JSON.parse(read('./receipt.json'));
const x=run(read('./factored-fourth-pressure.cjs'));
assert.deepEqual(x,w.factored);
const input=read('../diffusive-offaxis-stress/offaxis-stress.cjs'),loc=input.indexOf('const grids=');
assert(loc>=0);
const ref=run(input.slice(0,loc)+`const N=16,t=trig(N),z=roots(N);let [state]=init(N,t,z);for(let k=0;k<4;k++)state=stepR(state,N,lattice);return readReal(N,t,state).pressure.slice(0,2).map(x=>x[0].map(String));\n`+input.slice(input.indexOf("})(...",loc)));
assert.deepEqual(ref,w.full19Directed260);
for(const [i,{dyadic260,finalPressurePeriodFaultDetected}] of x.pressure.entries()){
 const [lo,hi]=dyadic260.map(BigInt),[a,b]=ref[i].map(BigInt);
 assert(a<lo&&hi<b&&finalPressurePeriodFaultDetected);
}
console.log('Both exact factored pressures match the directed full-population comparison.');
