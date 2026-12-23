// Hero fixtures are native MDL submodels anchored to the authored BSP,
// verified before the engine starts. No HTML/canvas overlay props.
import layout from './atrium-layout.json' with {type:'json'};
const expected={'atrium_archive_console':layout.heroProps.archive,'atrium_service_sign':layout.heroProps.serviceSign,'atrium_ration_counter':layout.heroProps.ration,'atrium_ration_yes':layout.heroProps.rationStatus,'atrium_ration_no':layout.heroProps.rationStatus};
const close=(a,b)=>Math.abs(a-b)<.001;
const sha=async data=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),x=>x.toString(16).padStart(2,'0')).join('');
export function validateHeroEntry(item){
 const placement=expected[item?.id];
 if(!placement||item.file!==item.id+'.mdl'||!/^[a-f0-9]{64}$/.test(item.sha256)||!Number.isInteger(item.bytes)||item.bytes<244||item.bytes>1024*1024||!Number.isInteger(item.triangles)||item.triangles>1800||item.triangles<1||item.nativeYaw!==0)return false;
 if(!Array.isArray(item.anchor)||item.anchor.length!==3||!item.anchor.every((v,i)=>Number.isFinite(v)&&close(v,placement.anchor[i])))return false;
 if(!Array.isArray(item.bounds)||item.bounds.length!==2||item.bounds.some(v=>!Array.isArray(v)||v.length!==3||!v.every(Number.isFinite)))return false;
 if(item.bounds[0].some((v,i)=>v>item.bounds[1][i]))return false;
 if(placement.foundation){
  const [lo,hi]=item.bounds,anchor=placement.anchor,f=placement.foundation,s=layout.unitsPerMeter;
  // Native coordinate Y is -world Z. All cabinet feet and projected
  // footprint are inside the actual BSP pedestal; no walk-through trunk.
  if(anchor[0]+lo[0]/s<f.x[0]-.02||anchor[0]+hi[0]/s>f.x[1]+.02||anchor[2]-hi[1]/s<f.z[0]-.02||anchor[2]-lo[1]/s>f.z[1]+.02||anchor[1]+lo[2]/s>f.y[1]+.03)return false;
 }
 return true;
}
export async function loadAtriumHero(fs){
 const url='/xash/atrium/hero/';
 const manifest=await fetch(url+'manifest.json').then(r=>{if(!r.ok)throw Error('Набор объектов Атриума отсутствует');return r.json();});
 if(manifest.version!==1||!Array.isArray(manifest.entries)||manifest.entries.length!==Object.keys(expected).length||new Set(manifest.entries.map(e=>e.id)).size!==Object.keys(expected).length||!manifest.entries.every(validateHeroEntry))throw Error('Объекты Атриума не прошли сверку размещения');
 const dir='/rodir/valve/models/hive';fs.mkdirTree(dir);
 for(const item of manifest.entries){
  const res=await fetch(url+item.file);if(!res.ok)throw Error('Нативная модель '+item.id+' недоступна');
  const bytes=new Uint8Array(await res.arrayBuffer());
  if(bytes.length!==item.bytes||String.fromCharCode(...bytes.subarray(0,4))!=='IDST'||await sha(bytes)!==item.sha256)throw Error('Нативная модель '+item.id+' не прошла сверку');
  const d=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
  if(d.getInt32(4,true)!==10||d.getInt32(72,true)!==bytes.length||item.bounds.some((a,i)=>a.some((n,k)=>!close(n,d.getFloat32((i?100:88)+4*k,true)))))throw Error('Нативная модель '+item.id+': некорректные границы');
  fs.writeFile(dir+'/'+item.file,bytes);
 }
 return manifest.entries;
}
export function activateAtriumHero(engine,entries){
 const placed=entries.filter(e=>!["atrium_ration_yes","atrium_ration_no"].includes(e.id));
 placed.forEach((e,i)=>{
  const [x,y,z]=e.anchor;
  engine.em.command('hive_static '+[i,e.id,(x*36).toFixed(3),(-z*36).toFixed(3),(y*36).toFixed(3),e.nativeYaw,0].join(' '));
 });
 engine.em.command('hive_begin');engine.em.command('hive_native_commit');
 document.body.dataset.atriumHeroCount=String(placed.length);
}

export function activateRationStatus(engine,decision){
 if(!['legal','witness'].includes(decision))return false;
 const [x,y,z]=layout.heroProps.rationStatus.anchor,model=decision==='witness'?'atrium_ration_yes':'atrium_ration_no';
 engine.em.command('hive_static '+[6,model,(x*36).toFixed(3),(-z*36).toFixed(3),(y*36).toFixed(3),0,0].join(' '));
 document.body.dataset.arrivalRationModel=model;return true;
}
