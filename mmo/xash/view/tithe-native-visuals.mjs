// Physical replacement props for the existing West A-17 and ledger anchors.
// No fake readiness: real MDL bytes must pass manifest/bounds/hash checks and
// native model-loading telemetry must acknowledge the exact selected state.
import {titheDomain} from './tithe-shift-domain.mjs';
export const TITHE_VISUAL_BASE='/xash/worlds/hive/tithe/r7-visuals/';
export const TITHE_VISUAL_MODES=Object.freeze({
 scale:Object.freeze(['idle','zeroed','reading','recorded','report','redistribute','negotiated']),
 ledger:Object.freeze(['pending','report','redistribute','negotiated'])
});
const SLOT={scale:0,ledger:2},KEY={scale:'westBox',ledger:'ledger'};
const expectedAnchor=(layout,kind)=>{const f=layout.heroProps[KEY[kind]].foundation;return[(f.x[0]+f.x[1])/2,f.y[1]+.12,(f.z[0]+f.z[1])/2];};
export function validateTitheVisualManifest(m,layout){
 const expected=Object.values(TITHE_VISUAL_MODES).reduce((n,a)=>n+a.length,0);
 if(m?.version!==1||m.zone!=='tithe'||!Array.isArray(m.entries)||m.entries.length!==expected||new Set(m.entries.map(e=>e.kind+':'+e.mode)).size!==expected||new Set(m.entries.map(e=>e.sha256)).size!==expected)throw Error('Неполный комплект весов и ведомости');
 for(const e of m.entries){
  const modes=TITHE_VISUAL_MODES[e.kind],id='hive_tithe_r7_'+e.kind+'_'+e.mode;
  if(!modes?.includes(e.mode)||e.id!==id||e.file!==id+'.mdl'||!Number.isInteger(e.bytes)||e.bytes<244||e.bytes>2*1024*1024||!Number.isInteger(e.triangles)||e.triangles<1||e.triangles>16000||!/^[a-f0-9]{64}$/.test(e.sha256)||!Array.isArray(e.anchor)||e.anchor.length!==3||e.anchor.some((v,i)=>!Number.isFinite(v)||Math.abs(v-expectedAnchor(layout,e.kind)[i])>.001))throw Error('Объект не соответствует физическому якорю');
 }
 return m.entries;
}
export async function inspectTitheVisualManifest(layout,fetcher=globalThis.fetch){
 try{const response=await fetcher(TITHE_VISUAL_BASE+'manifest.json');if(!response.ok)return{status:'unavailable'};const entries=validateTitheVisualManifest(await response.json(),layout);return{status:'ready',entries};}catch{return{status:'unavailable'};}
}
export async function prepareTitheVisuals(fs,layout,fetcher=globalThis.fetch){
 const manifest=await inspectTitheVisualManifest(layout,fetcher);if(manifest.status!=='ready')throw Error('Склад не готов: отсутствует проверенный комплект весов/ведомости. Дело не изменено.');
 const dir='/rodir/valve/models/hive';fs.mkdirTree(dir);
 for(const e of manifest.entries){
  const response=await fetcher(TITHE_VISUAL_BASE+e.file);if(!response.ok)throw Error('Отсутствует физический объект '+e.id);
  const bytes=new Uint8Array(await response.arrayBuffer());if(bytes.length!==e.bytes||String.fromCharCode(...bytes.slice(0,4))!=='IDST')throw Error('Некорректная модель весов или ведомости');
  const d=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength),hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');
  if(d.getInt32(4,true)!==10||d.getInt32(72,true)!==bytes.length||hash!==e.sha256)throw Error('Модель не прошла контроль целостности');
  const bounds=[88,100].map(o=>[d.getFloat32(o,true),d.getFloat32(o+4,true),d.getFloat32(o+8,true)]);
  if(bounds.flat().some(v=>!Number.isFinite(v))||bounds[0].some((v,i)=>bounds[1][i]-v<=.001||Math.abs(v)>180||Math.abs(bounds[1][i])>180))throw Error('Неверные границы физического объекта');
  for(const [count,offset,stride,max] of [[140,144,112,128],[164,168,176,32],[172,176,104,4],[180,184,80,64],[204,208,76,32]]){const n=d.getInt32(count,true),o=d.getInt32(offset,true);if(n<1||n>max||o<244||o+n*stride>bytes.length)throw Error('Неполная структура модели весов или ведомости');}
  fs.writeFile(dir+'/'+e.file,bytes);
 }
 return manifest.entries;
}
export function createTitheVisualController(engine,entries,{notify=()=>{}}={}){
 const byMode=new Map(entries.map(e=>[e.kind+':'+e.mode,e])),current={scale:null,ledger:null};
 function show(kind,mode,{retry=false}={}){
  const entry=byMode.get(kind+':'+mode);if(!entry)throw Error('Нет проверенной модели '+kind+' '+mode);
  if(current[kind]?.mode===mode&&(current[kind].ready||!retry))return;
  current[kind]={mode,id:entry.id,ready:false};const [x,y,z]=entry.anchor;
  engine.em.command('hive_static '+[SLOT[kind],entry.id,(x*36).toFixed(3),(-z*36).toFixed(3),(y*36).toFixed(3),0,0].join(' '));
  notify(kind,mode,false);
 }
 function observe(line){
  const m=/(?:^|\s)HIVE_ACTOR_LOADED models\/hive\/(hive_tithe_r7_[a-z_]+)\.mdl(?:\s|$)/.exec(line);if(!m)return false;
  for(const kind of Object.keys(current)){const c=current[kind];if(c?.id===m[1]){c.ready=true;notify(kind,c.mode,true);return true;}}
  return false;
 }
 const ready=(kind,mode)=>current[kind]?.mode===mode&&current[kind]?.ready===true;
 const outcomeReady=s=>Boolean(s.decision&&ready('scale',s.decision)&&ready('ledger',s.decision));
 const sync=s=>{show('scale',s.decision??(s.progress.items.titheMeasurement?'recorded':'idle'));show('ledger',s.decision??'pending');};
 async function wait(kind,mode,{timeout=12000}={}){
  const deadline=performance.now()+timeout;
  while(performance.now()<deadline){if(ready(kind,mode))return true;if(current[kind]?.mode!==mode)return false;await new Promise(r=>setTimeout(r,60));}
  return ready(kind,mode);
 }
 return{show,observe,ready,outcomeReady,sync,wait,snapshot:()=>structuredClone(current)};
}
// The replay domain can verify already-recorded history without a renderer,
// but real new choices cannot award a scale reading or outcome observation
// unless the physical model state was just acknowledged natively.
export function createNativeTitheDomain(visuals){
 const isMeasure=id=>id==='tithe-measure'||id==='tithe-measure-assisted';
 return {...titheDomain,
  options(s,target){return titheDomain.options(s,target).filter(a=>!isMeasure(a.id)||visuals.ready('scale','idle')||visuals.ready('scale','zeroed')||visuals.ready('scale','reading')).filter(a=>!['tithe-observe-stock','tithe-observe-allocation','tithe-exit'].includes(a.id)||visuals.outcomeReady(s));},
  append(save,event){
   const s=titheDomain.state(save);
   if(isMeasure(event.action)&&!visuals.ready('scale','reading'))return null;
   if(['tithe-observe-stock','tithe-observe-allocation','tithe-exit'].includes(event.action)&&!visuals.outcomeReady(s))return null;
   return titheDomain.append(save,event);
  }
 };
}
