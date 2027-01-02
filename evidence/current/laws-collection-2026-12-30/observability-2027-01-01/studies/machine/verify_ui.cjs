// Execute the unchanged embedded JS against a small DOM stub, without network access.
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const html=fs.readFileSync(__dirname+'/CRAM_Fold_Engine.html','utf8');
const els={};
for(const [,id] of html.matchAll(/ id=(\w+)/g))els[id]={style:{},options:[],add(v){this.options.push(v)},click(){if(!this.disabled)this.onclick()}};
function Option(text,value){this.text=text;this.value=value}
const ctx=vm.createContext({document:{getElementById:id=>els[id]},Option});
function run(x){return vm.runInContext(x,ctx)}
run(html.split('<script>')[1].split('</script>')[0]);
const state=()=>run('get().map(String).join(",")')
assert.equal(state(),'5754,9202,4,30,2,1');
els.block.click();assert.equal(state(),'7574,11022,364,34,2,6');
els.tick.click();assert.equal(state(),'7575,11023,0,35,3,7');
els.undo.click();els.undo.click();assert.equal(state(),'5754,9202,4,30,2,1');
els.rank.click();assert.equal(state(),'5754,9202,4,30,2,1'.replace('5754',''+((5754+18334680)%30030)).replace(/,1$/,',2'));
els.reset.click();els.s.value='9203';els.load.click();assert.match(els.message.textContent,/Rejected/);
els.mirror.click();assert.match(els.route.textContent,/F46 faces F74/);
els.prev.click();els.mirror.click();assert.match(els.route.textContent,/F25 faces F24/);
els.amount.value='-1820';els.add.click();els.block.click();assert.equal(state(),'5754,9202,4,30,2,1');
els.half.click();assert.equal(run('get()[3]'),30n);
els.half.click();assert.equal(run('get()[3]'),30n);
assert.equal(els.face.options.length,78);
const samples=run(`let count=0;for(let j=0n;j<18334680n;j+=211n){r=j%30030n;s=j%13432n;let v=get();if(v[2]!=j%365n||v[3]!=(j/365n)%52n||out(780n,196n)!=j%780n||out(1820n,456n)!=j%1820n||out(11960n,10856n)!=j%11960n||out(260n,196n)!=j%260n)throw Error(String(j));count++}count`);
console.log('UI handlers and integer projections passed for',samples,'samples.');
