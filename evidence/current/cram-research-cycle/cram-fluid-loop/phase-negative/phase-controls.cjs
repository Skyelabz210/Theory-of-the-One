"use strict";
const fs=require("node:fs");
const input=fs.readFileSync(process.argv[2],"utf8").split("\nconsole.log(JSON.stringify(run")[0];
const body=input.replace('function collision(a,stat){','function collision(a,stat,carry){')
.replace(' const ds=diff(j);\n const rem72=',` const ds=pairs.map((c,k)=>{
   if(k<3)return 0n;
   const a=dot(c,j)+carry.a[k];
   carry.a[k]=mod(a,6n);
   return floor(a,6n);
 });
 for(let k=0;k<3;k++)ds[k]=j[k]-sum(ds.map((x,i)=>x*pairs[i][k]));
 const old=carry.b;
 const rem72=`)
.replace('+36n*(1n-ds[i]),72n));','-36n*ds[i]+old[i],72n));\n carry.b=rem72;')
.replace('+36n*(1n-ds[i]);','-36n*ds[i]+old[i];');
if(!body.includes("carry.b=rem72"))throw Error("pinned source structure changed");
const test="\nfunction phaseTests(){\n const empty=()=>({a:Array(9).fill(3n),b:Array(9).fill(36n)});\n const physical=(a,k)=>m(a[k]);\n const rho0s=Array(8).fill(10000n);\n const pulse=rho0s.map((r,k)=>r+(k===0?1n:0n));\n const weak=[0n,1n,2n,1n,0n,-1n,-2n,-1n];\n const planeStream=a=>a.map((_,x)=>v.map(([dx],j)=>a[(x+8-dx)&7][j]));\n const seed=(r,y)=>r.map((x,i)=>{\n    const a=Array(19).fill(0n),j=y[i];a[0]=x-abs(j);a[j<0n?4:3]=abs(j);\n    return scalar(a,\"two-round\");\n });\n function profile(name,rho,jy){\n    let f=seed(rho,jy), f0=f;\n    let a=ps.map(p=>f.map(q=>q.map(x=>mod(x,p))));\n    const cells=f.map(empty), initial=f.map(empty), ledA=f.map(()=>Array(9).fill(0n)),ledB=f.map(()=>Array(9).fill(0n));\n    const report={name,mass:0n,momentum:[0n,0n,0n],firstResponse:null,samples:[],maxCumulativeDif:0n,maxCumulativeSum:0n,maxRhoRipple:0n};\n    const orig=m(Array.from({length:19},(_,i)=>sum(f.map(x=>x[i]))));\n    let checks=0;\n    for(let t=1;t<=32;t++){\n      const stat={maxD:0n,maxJ:0n,negativeProducts:0};\n      const g=ps.map(()=>[]);\n      const scalarNext=[];\n      for(let x=0;x<N;x++){\n        const before=m(f[x]), [r,...j]=before,d=r-center;\n        const actual=collision(a.map(z=>z[x]),stat,cells[x]);\n        for(let l=0;l<ps.length;l++)g[l].push(actual[l]);\n        const read=actual[0].map((_,i)=>readField(actual.map(z=>z[i]),0n,100000n,\"carry output\",true));\n        const ts=pro(j).map(w=>round(w*poly(d,D),D));\n        for(let i=0;i<9;i++){\n         const ds=read[2*i+1]-read[2*i+2], s=read[2*i+1]+read[2*i+2];\n         if(i>=3){\n          ledA[x][i]+=6n*ds-dot(pairs[i],j);\n          assert(ledA[x][i]===initial[x].a[i]-cells[x].a[i],\"diff telescoping\");\n          if(abs(ledA[x][i])>report.maxCumulativeDif)report.maxCumulativeDif=abs(ledA[x][i]);\n         }\n         ledB[x][i]+=36n*s-weights[i]*(2n*r+9n*form(pairs[i],ts)-3n*sum(ts.slice(0,3)));\n         assert(ledB[x][i]===initial[x].b[i]-cells[x].b[i],\"sum telescoping\");\n         if(abs(ledB[x][i])>report.maxCumulativeSum)report.maxCumulativeSum=abs(ledB[x][i]);\n        }\n        assert(m(read).every((v,i)=>v===before[i]),\"cell conservation\");\n        scalarNext.push(read);checks+=19*ps.length;\n      }\n      a=g.map(planeStream);\n      f=planeStream(scalarNext);\n      const all=m(Array.from({length:19},(_,i)=>sum(f.map(x=>x[i]))));\n      assert(all.every((v,i)=>v===orig[i]),\"global conservation\");\n      report.mass=all[0]; report.momentum=all.slice(1);\n      const per=f.map(m), init=f0.map(m);\n      if(!report.firstResponse && per.some((a,i)=>a.some((v,k)=>v!==init[i][k])))report.firstResponse=t;\n      for(const x of per)if(abs(x[0]-center)>report.maxRhoRipple)report.maxRhoRipple=abs(x[0]-center);\n      if(t<=8 || t===32)report.samples.push([t,per.map(m=>m[1]),per.map(m=>m[2]),per.map(m=>m[0]-center)]);\n    }\n    report.readLaneChecks=checks;\n    return report;\n }\n return [profile(\"pressure\",pulse,Array(8).fill(0n)),profile(\"shear\",rho0s,weak),profile(\"combined\",pulse,weak)];\n}\n";
const out=new Function(body+test+"return phaseTests();")();
console.log(JSON.stringify(out,(_,x)=>typeof x==="bigint"?String(x):x,2));

