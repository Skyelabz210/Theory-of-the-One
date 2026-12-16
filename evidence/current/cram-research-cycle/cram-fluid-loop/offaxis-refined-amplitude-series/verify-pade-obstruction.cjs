const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=p=>fs.readFileSync(require.resolve(p),'utf8');
const source=read('./offaxis-pade-obstruction.cjs');
const want=JSON.parse(read('./pade-obstruction-receipt.json'));
const got=[[193,false],[193,true],[257,true]].map(([p,full])=>{
 let out;vm.runInNewContext(source,{process:{argv:['node','script',String(p),'130'],env:{FULL:full?'1':'0'}},console:{log:x=>out=JSON.parse(x)}});
 return out;
});
assert.deepEqual(got,want);
assert.deepEqual(got[0].targets,got[1].targets);
console.log('Both Padé obstructions and same-prime coefficient replay verified.');
