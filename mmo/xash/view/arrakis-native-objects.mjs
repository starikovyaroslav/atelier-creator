// R4 physical fixtures: exact native MDL bytes + per-state model-loaded ACK.
// Water and condenser use original physically backed hero slots. Branch
// signs use independent static slots and remain noncolliding presentation.
import {ARRAKIS_OBJECTS} from './arrakis-object-proof.mjs';
import {arrakisState,arrakisOptions,arrakisAppend,writeArrakis,arrakisActions} from './arrakis-state.mjs';
const BASE='/xash/worlds/arrakis/basin/r4-objects/';
export const ARRAKIS_NATIVE_MODES=Object.freeze({water:Object.freeze(['sealed','open','filled']),condenser:Object.freeze(['idle','inspected','recovered','community','expedition']),shade:Object.freeze(['marker']),direct:Object.freeze(['marker'])});
const SLOTS={water:0,condenser:1,shade:4,direct:5};
function anchor(layout,kind){if(kind==='shade'||kind==='direct')return layout.interactions.find(x=>x.id===kind+'-route')?.position;const f=layout.heroProps[kind==='water'?'waterRack':'station'].foundation;return[(f.x[0]+f.x[1])/2,f.y[1]+.12,(f.z[0]+f.z[1])/2];}
const digest=async raw=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',raw)),v=>v.toString(16).padStart(2,'0')).join('');
export function validateArrakisObjectManifest(m,layout){
 const count=Object.values(ARRAKIS_NATIVE_MODES).reduce((s,a)=>s+a.length,0);if(m?.version!==1||m.zone!=='basin'||m.protocol!==2||!Array.isArray(m.entries)||m.entries.length!==count||new Set(m.entries.map(v=>v.kind+':'+v.mode)).size!==count||new Set(m.entries.map(v=>v.sha256)).size!==count)throw Error('Неполный комплект оборудования экспедиции');
 for(const e of m.entries){const id='hive_arrakis_r4_'+e.kind+'_'+e.mode,expected=anchor(layout,e.kind);if(!ARRAKIS_NATIVE_MODES[e.kind]?.includes(e.mode)||e.id!==id||e.file!==id+'.mdl'||!Number.isInteger(e.bytes)||e.bytes<244||e.bytes>1048576||!Number.isInteger(e.triangles)||e.triangles<1||e.triangles>1600||!/^[a-f0-9]{64}$/.test(e.sha256)||!expected||!Array.isArray(e.anchor)||e.anchor.length!==3||e.anchor.some((v,i)=>!Number.isFinite(v)||Math.abs(v-expected[i])>.001))throw Error('Оборудование не соответствует месту установки');}
 return m.entries;
}
export async function prepareArrakisObjects(fs,layout,fetcher=globalThis.fetch){
 const req=await fetcher(BASE+'manifest.json');if(!req.ok)throw Error('Нет проверенного комплекта оборудования экспедиции');const entries=validateArrakisObjectManifest(await req.json(),layout),dir='/rodir/valve/models/hive';fs.mkdirTree(dir);
 for(const e of entries){const r=await fetcher(BASE+e.file);if(!r.ok)throw Error('Не загружено оборудование '+e.id);const bytes=new Uint8Array(await r.arrayBuffer()),d=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);if(bytes.length!==e.bytes||String.fromCharCode(...bytes.slice(0,4))!=='IDST'||d.getInt32(4,true)!==10||d.getInt32(72,true)!==bytes.length||await digest(bytes)!==e.sha256)throw Error('Ресурс оборудования не прошёл контроль');const bounds=[88,100].map(o=>[d.getFloat32(o,true),d.getFloat32(o+4,true),d.getFloat32(o+8,true)]);if(bounds.flat().some(v=>!Number.isFinite(v)||Math.abs(v)>80)||bounds[0].some((v,i)=>bounds[1][i]-v<=.001))throw Error('Неверные границы оборудования');for(const [count,offset,stride,max] of [[140,144,112,128],[164,168,176,32],[172,176,104,4],[180,184,80,64],[204,208,76,32]]){const n=d.getInt32(count,true),o=d.getInt32(offset,true);if(n<1||n>max||o<244||o+n*stride>bytes.length)throw Error('Неполная нативная модель оборудования');}fs.writeFile(dir+'/'+e.file,bytes);}
 return entries;
}
export function createArrakisObjectController(engine,entries,{notify=()=>{}}={}){
 const byMode=new Map(entries.map(e=>[e.kind+':'+e.mode,e])),byId=new Map(entries.map(e=>[e.id,e])),current={},lastLoaded={};
 function issue(e){const [x,y,z]=e.anchor;engine.em.command('hive_static '+[SLOTS[e.kind],e.id,(x*36).toFixed(3),(-z*36).toFixed(3),(y*36).toFixed(3),0,0].join(' '));}
 function show(kind,mode,{retry=false}={}){const e=byMode.get(kind+':'+mode);if(!e)throw Error('Неверное состояние оборудования');const old=current[kind];if(old?.mode===mode&&!retry)return;current[kind]={mode,id:e.id,ready:lastLoaded[kind]===e.id};issue(e);notify(kind,mode,current[kind].ready);}
 function observe(line){const m=/(?:^|\s)HIVE_ACTOR_LOADED models\/hive\/(hive_arrakis_r4_[a-z_]+)\.mdl(?:\s|$)/.exec(line);if(!m)return false;const e=byId.get(m[1]);if(!e)return false;lastLoaded[e.kind]=e.id;const c=current[e.kind];if(!c)return false;c.ready=c.id===e.id;notify(e.kind,c.mode,c.ready);if(!c.ready)issue(byMode.get(e.kind+':'+c.mode));return true;}
 const ready=(kind,mode)=>current[kind]?.mode===mode&&current[kind].ready===true;
 function sync(s){show('water',s.used['take-water']?'filled':'sealed');show('condenser',s.decision??(s.used['recover-water']?'recovered':'idle'));show('shade','marker');show('direct','marker');}
 async function wait(kind,mode,{timeout=12000,cancelled=()=>false}={}){const end=performance.now()+timeout;while(performance.now()<end&&!cancelled()){if(ready(kind,mode))return true;if(current[kind]?.mode!==mode)return false;await new Promise(r=>setTimeout(r,60));}return !cancelled()&&ready(kind,mode);}
 return{show,sync,observe,ready,wait,snapshot:()=>structuredClone(current)};
}
export function createNativeArrakisDomain(visuals){return{state:save=>({...arrakisState(save),chapter:'basin'}),all:arrakisActions,options:(s,target)=>[...arrakisOptions(s,target),...(s.scenePending&&!s.sceneSeen&&(!target||target==='lookout')?[{id:'resume-worm',target:'lookout',label:'Продолжить наблюдение'}]:[])],append(save,event){if(save.version===2){const c=ARRAKIS_OBJECTS[event.action];if(c&&!visuals?.ready(c.kind,c.final))return null;if(event.action==='cross-shade'&&!visuals?.ready('shade','marker'))return null;if(event.action==='cross-direct'&&!visuals?.ready('direct','marker'))return null;}return arrakisAppend(save,event);},write:writeArrakis,scene:true};}
