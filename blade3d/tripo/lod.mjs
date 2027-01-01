import fs from 'fs'; import {MeshoptSimplifier as S} from 'meshoptimizer'; await S.ready; if(S.useExperimentalFeatures!==undefined) S.useExperimentalFeatures=true;
// in: jobs.json [{pos,att,idx,n,t,want:[..],err}] ; out: idx files
const [,,dir]=process.argv; const J=JSON.parse(fs.readFileSync(dir+'/jobs.json')); const out=[];
const f=(p,T)=>{const b=fs.readFileSync(dir+'/'+p);return new T(b.buffer.slice(b.byteOffset,b.byteOffset+b.length));};
for(const j of J){ const P=f(j.name+'.pos',Float32Array),A=f(j.name+'.att',Float32Array),L=f(j.name+'.lock',Uint8Array); let I=f(j.name+'.idx',Uint32Array); const R=[];
 j.want.forEach((w,k)=>{ const [r,e]=S.simplifyWithAttributes(I,P,3,A,5,[j.wn,j.wn,j.wn,j.wu,j.wu],L,w*3,1e9,['ErrorAbsolute']); let q=r; if(q.length>w*3*1.6){ const s=S.simplifySloppy? null:null; } fs.writeFileSync(dir+'/'+j.name+'.'+k,Buffer.from(q.buffer,q.byteOffset,q.byteLength)); R.push(q.length/3+' ('+(e*1000).toFixed(1)+' mm)'); }); out.push(j.name+': '+(I.length/3)+' -> '+R.join(', ')); }
console.log(out.join('\n'));
