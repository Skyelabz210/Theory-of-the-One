'use strict';
const mod=(n,m)=>((n%m)+m)%m;
function check(x){if(!x)throw Error('failed check');}
function inv(u,m){for(let t=1n;t<m;t++)if(mod(u*t,m)===1n)return t;throw Error('not unit');}
const M=9375n,A=109375n,d=3125n,P5=15625n,W=125n;
const tagX='pulse/sample/7:X@epoch-4',tagY='pulse/sample/7:Y@epoch-4';
const read=(n,m,tag)=>({r:mod(n,m),m,tag}); // Oracle/acquisition; not a query operand
function normalized(ro,so){
  if(ro.tag!==tagY||so.tag!==tagY||ro.m!==M||so.m!==A)throw Error('binding/frame');
  const phase=mod(so.r-ro.r,A);
  if(phase%d)throw Error('inconsistent overlap');
  const k5=mod((phase/d)*2n,5n); // universal phase query, then target projection
  const baseY=mod(ro.r, P5);
  if(baseY%625n)throw Error('Y valuation inconsistent');
  return mod(baseY/625n+15n*k5,25n);
}
function output(rx,ry,sy){
  if(rx.tag!==tagX||rx.m!==25n||rx.r%5n)throw Error('X binding/frame/valuation');
  return 5n*mod((rx.r/5n)**5n*inv(normalized(ry,sy),25n),25n);
}
const direct=(x,y,p=5n)=>p===5n?5n*mod((mod(x,25n)/5n)**5n*inv(mod(y,P5)/625n,25n),25n):mod(x**5n*inv(y,p),p);
const candidate=(x,y)=>output(read(x,25n,tagX),read(y,M,tagY),read(y,A,tagY));
let matches=0,magnitude=0;
for(let u=-100n;u<=100n;u++)for(let v=-100n;v<=100n;v++){
  if(u%5n===0n||v%5n===0n)continue;
  let x=5n*(u+5n*10n**90n),y=625n*(v-525n*10n**90n);
  check(candidate(x,y)===direct(x,y));matches++;
  check(candidate(x,y)===candidate(5n*u,625n*v));magnitude++;
}
const results=[[5n,625n],[30n,625n],[-140n,-16875n],[5n,66250n],[40n,625n]].map(([x,y])=>[x,y,candidate(x,y)].map(String));
function expectFailure(f,name){try{f();}catch(e){check(e.message===name);return;}check(false);}
const rx=read(5n,25n,tagX),ry=read(625n,M,tagY),sy=read(625n,A,tagY),sw=read(3750n,A,tagY);
expectFailure(()=>output(rx,ry,{...sw,tag:tagY+'wrong epoch'}),'binding/frame');
expectFailure(()=>output(rx,ry,{...sw,tag:tagX}),'binding/frame');
expectFailure(()=>output(rx,ry,read(626n,A,tagY)),'inconsistent overlap');
check(output(rx,ry,sw)===105n && output(rx,ry,sy)===5n); // forged matching label: numeric check cannot reject
check(mod(66250n-625n,M)===0n && mod(66250n-625n,7n*d)===0n && candidate(5n,66250n)!==5n);
check(mod(40n-5n,5n)===0n && mod(40n-5n,7n)===0n && candidate(40n,625n)!==5n);
const y2=625n+328125n;
check(mod(y2,M)===mod(625n,M)&&mod(y2,A)===mod(625n,A)&&candidate(5n,y2)===5n);
check(direct(5n,y2,11n)===3n && direct(5n,625n,11n)===5n);
console.log(JSON.stringify({matches,magnitude,results,forged:'5 -> 105',outside11:'5 -> 3'}));
