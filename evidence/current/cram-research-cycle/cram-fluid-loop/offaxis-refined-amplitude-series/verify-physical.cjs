const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const run=(source)=>{let out;vm.runInNewContext(source,{process:{argv:[],env:{}},console:{log:s=>out=JSON.parse(s)}});return out;};
const input=fs.readFileSync(require.resolve('../diffusive-offaxis-stress/offaxis-stress.cjs'),'utf8');
const loc=input.indexOf("const grids=");
assert(loc>=0);
const reference=run(input.slice(0,loc)+`const N=16,t=trig(N),z=roots(N);let [state]=init(N,t,z);for(let k=0;k<4;k++)state=stepR(state,N,lattice);return readReal(N,t,state).pressure.slice(0,2).map(x=>x[0].map(String));\n`+input.slice(input.indexOf("})(...",loc)));
const replay=fs.readFileSync(require.resolve('./offaxis-amplitude.cjs'),'utf8');
const receipt=JSON.parse(fs.readFileSync(require.resolve('./receipt.json'),'utf8'));
assert.deepEqual(reference,receipt.referenceDyadic260);
for(const [d,w,num,pow] of [[12,155,788n,13n],[16,205,431n,16n]]){
 const actual=run(replay.replace('const degree=process.argv[2]===undefined?16:Number(process.argv[2]);','const degree='+d+';'));
 assert.deepEqual(actual,receipt.results[d]);
 assert.equal(actual.width,w);
 const B=BigInt(actual.majorantScale);
 for(const row of actual.radius2)assert(1000n*BigInt(row.rhoDelta)<201n*B);
 for(let k=0;k<2;k++){
  const [low,high]=actual.realIntervals[k].map(BigInt),[refLow,refHigh]=reference[k].map(BigInt);
  assert(low<=refLow&&refHigh<=high);
  assert(BigInt(actual.records.at(-1)['pressureTail'+k][0])*10n**pow<num*B);
 }
}
console.log('Both amplitude orders reproduce and contain the independent matched-time pressures.');
