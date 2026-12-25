import assert from 'node:assert/strict';import {readFileSync,writeFileSync} from 'node:fs';import {createHash} from 'node:crypto';
import {deformSource,fitAttachment,gameAppearance,selectedGarments,GARMENTS} from '../hive-shift-v35-watchman-checked-dist/atelier/v10/src/state.mjs';
import {npcAppearance} from '../hive-shift-v35-watchman-checked-dist/assets/v10/npc-appearance.js';
const root=new URL('../hive-shift-v35-watchman-checked-dist/atelier/v10/src/assets/',import.meta.url),file=n=>readFileSync(new URL(n,root)),json=n=>JSON.parse(file(n+'.json')),hash=n=>createHash('sha256').update(file(n)).digest('hex');
const mesh=json('female');mesh.male=json('male-morphs');mesh.felinid=json('felinid-morphs');const tail=json('felinid-tail');
const s=npcAppearance('felinid',gameAppearance);assert.equal(s.head,'felinid');assert.equal(s.height,166);assert.equal(s.tailLength,112);assert.equal(s.kit,'merchant');
const source=deformSource(mesh,s),human=deformSource(mesh,{...s,head:'human'}),tf=fitAttachment(tail.fit,source,new Float32Array(tail.fit.rows.length*3));
let floor=Infinity,top=-Infinity;for(const id of mesh.refs){floor=Math.min(floor,source[3*id+1]);if(Math.abs(mesh.vertices[id][0])<.66)top=Math.max(top,source[3*id+1]);}
const scale=s.height/100/(top-floor);
for(const name of selectedGarments(s))if(GARMENTS[name].slot==='footwear'){const g=json(name),f=fitAttachment(g.fit,source,new Float32Array(g.fit.rows.length*3));for(const id of g.refs)floor=Math.min(floor,f[id*3+1]);}
const p=new Float32Array(tail.refs.length*3);for(let i=0;i<tail.refs.length;i++){const id=tail.refs[i]*3;p.set([tf[id]*scale,(tf[id+1]-floor)*scale+.065,tf[id+2]*scale],i*3);}
let rootY=-Infinity,rootZ=-Infinity;for(let i=0;i<tail.refs.length;i++){rootY=Math.max(rootY,p[i*3+1]);rootZ=Math.max(rootZ,p[i*3+2]);}
let far=0;for(let i=0;i<tail.refs.length;i++)far=Math.max(far,Math.hypot(rootY-p[i*3+1],rootZ-p[i*3+2]));
const rest=new Float32Array(p.length),flex=new Float32Array(tail.refs.length);for(let i=0;i<tail.refs.length;i++){const x=p[i*3],y=p[i*3+1],z=p[i*3+2],t=Math.min(1,Math.hypot(rootY-y,rootZ-z)/Math.max(.01,far)),l=1+(s.tailLength/100-1)*t;rest.set([x*l+.11*t*t,rootY+(y-rootY)*l+.035*t*t,rootZ+(z-rootZ)*l],i*3);flex[i]=t;}
assert(rest.every(Number.isFinite)&&flex.every(Number.isFinite)&&Math.max(...flex)===1);
const vertices=Array.from(source).map((v,i)=>i%3===0?v*scale:i%3===1?(v-floor)*scale:v*scale);
const motion=Array.from(source).map((v,i)=>(v-human[i])*scale);
const headMorphs=[];for(let i=0;i<source.length/3;i++){const d=Math.hypot(...motion.slice(3*i,3*i+3));if(d>.001)headMorphs.push({id:i,meters:d,position:vertices.slice(3*i,3*i+3)});}
const rig=JSON.parse(readFileSync(new URL('./rig/default.mhskel',import.meta.url))),weights=JSON.parse(readFileSync(new URL('./rig/default_weights.mhw',import.meta.url)));assert(rig.license===weights.license&&weights.license==='CC0');
const nw={};for(const [bone,rows] of Object.entries(weights.weights))for(const [id,w] of rows)if(headMorphs.some(q=>q.id===id))(nw[id]??={})[bone]=w;
const headSupport=headMorphs.map(q=>({...q,weights:nw[q.id]??{}}));const j=n=>rig.joints[n].reduce((a,id)=>a.map((v,k)=>v+vertices[3*id+k]/rig.joints[n].length),[0,0,0]);
const rootBone=rig.bones.spine05;const rootAnchor=j(rootBone.head);
const out={scope:'exact CPU recreation of source body morphology and source tail updateFelineTail before scene renderer; not actual source snapshot',preset:s,scale,floor,rootAnchor,rootY,rootZ,far,tail:{rest:Array.from(rest),flex:Array.from(flex),refs:tail.refs,indices:tail.indices,source:tail.source},headSupport,sourceHashes:Object.fromEntries(['female.json','male-morphs.json','felinid-morphs.json','felinid-tail.json'].map(n=>[n,hash(n)]))};
writeFileSync(new URL('./sari-feline-rest.exact-source.json',import.meta.url),JSON.stringify(out));console.log({restVertices:rest.length/3,flex:[Math.min(...flex),Math.max(...flex)],headMorphs:headMorphs.length,scale,floor,rootAnchor,rootY,rootZ,far,sourceHashes:out.sourceHashes});
