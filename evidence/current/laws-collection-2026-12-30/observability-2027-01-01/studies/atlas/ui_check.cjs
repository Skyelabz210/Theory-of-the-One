const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const src=fs.readFileSync('CRAM_Atlas.html','utf8'),els={};
for(let [,id] of src.matchAll(/ id="(\w+)"/g))els[id]={value:''};
const ctx=vm.createContext({document:{getElementById:id=>els[id]}});
const run=code=>vm.runInContext(code,ctx);
run(src.split('<script>')[1].split('</script>')[0]);
assert.equal(run('c.q.join()'),'5754,9202,1314');
els.step.onclick();assert.equal(els.mid.textContent,'4 Eb');
els.step.onclick();assert.equal(els.mid.textContent,'5 Ben');
run("go('F70','LINK',13)");assert.equal(els.mid.textContent,'10 Ben');
els.flip.onclick();assert.equal(run('db.faces[slot].id'),'F50');els.flip.onclick();
els.all.onclick();console.log(els.message.textContent);
assert.match(els.message.textContent,/129 contexts · 3143 additions/);
const trace=fs.readFileSync('trace.csv','utf8').trim().split(/\r?\n/).slice(1);
let seen=0;
for(const l of trace){
 const [key,pc,row,col,num,sign,op,r,s,b,h,e,v,m,a]=l.split(',');
 if(pc==='1')run("select('"+key+"');seek(0)");
 els.step.onclick();
 assert.equal(run('[...c.q,port(c.q,365),port(c.q,11960),port(c.q,584),port(c.q,780)].join()'),[r,s,b,h,e,v,m].join());
 seen++;
}
run("go('F31','LIFT',8)");assert.equal(els.mid.textContent,'10 Etznab');
els.rev.onclick();els.row.onclick();assert.equal(run('c.pc'),8);
els.r.value='1';els.s.value='0';els.b.value='';els.load.onclick();assert.match(els.message.textContent,/Rejected/);
els.r.value='0';els.load.onclick();assert.equal(run('port(c.q,4680)'),'—');
for(let i=0;i<78;i++){run("nav("+i+")");els.flip.onclick();assert.equal(run('slot'),77-i)}
console.log('Compared JS against Python for '+seen+' states and tested 78 flips.');
run("go('F31','BUILD31',147)");for(let i=0;i<3;i++)els.step.onclick();
assert.match(els.log.textContent,/Matches P31/);assert.equal(run("c.q.join()"),'11310,10244,6900');
run("go('F70','LINK',13)");assert.match(els.guide.textContent,/F25/);
for(const f of ['F26','F27','F28','F25']){for(let i=0;i<8;i++)els.step.onclick();assert.match(els.guide.textContent,new RegExp(f))}
console.log('F31 three-step demo and live bearer dispatch passed.');
