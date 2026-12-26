// Additional independent CC0 work/records props. No hidden change to
// industrial baseline. Six explicitly reserved, previously unoccupied slots.
const sources={ph_toolchest:'metal_tool_chest',ph_commode:'GothicCommode_01'};
export const GALLERY_PLACEMENTS=Object.freeze([
 [22,'ph_sconce',7.46,3.04,5.1,90], [23,'ph_pipe',7.52,4.15,4.5,90],
 [35,'ph_toolchest',7.80,1.08,5.1,90], [36,'ph_commode',-16.90,.15,12.2,90],
 [37,'ph_toolchest',-7.20,.22,-16.3,0], [47,'ph_sconce',7.46,3.04,.5,90]
]);
export async function loadShiftGallery(fs){
 const base='/xash/shift/gallery/',m=await fetch(base+'manifest.json').then(r=>{if(!r.ok)throw Error('Нет набора мастерской');return r.json()});
 const ids=Object.keys(sources);if(m.version!==1||m.entries?.length!==ids.length||new Set(m.entries.map(e=>e.id)).size!==ids.length||!m.entries.every(e=>ids.includes(e.id)))throw Error('Неверный набор мастерской');
 await Promise.all(m.entries.map(async e=>{
  if(e.file!==e.id+'.mdl'||e.license!=='CC0'||e.source!=='https://polyhaven.com/a/'+sources[e.id]||!Number.isInteger(e.bytes)||e.bytes<244||e.bytes>1048576||!/^[a-f0-9]{64}$/.test(e.sha256))throw Error('Метаданные мастерской');
  const b=new Uint8Array(await fetch(base+e.file).then(r=>{if(!r.ok)throw Error('Нет объекта мастерской');return r.arrayBuffer()})),v=new DataView(b.buffer),hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),c=>c.toString(16).padStart(2,'0')).join('');
  if(b.length!==e.bytes||String.fromCharCode(...b.slice(0,4))!=='IDST'||v.getInt32(4,true)!==10||v.getInt32(72,true)!==b.length||v.getInt32(140,true)!==1||v.getInt32(164,true)!==1||hash!==e.sha256)throw Error('Объект мастерской не прошёл сверку');
  fs.writeFile('/rodir/valve/models/hive/'+e.file,b);
 }));
}
export function activateShiftGallery(engine,weighHall=false){
 GALLERY_PLACEMENTS.filter(([slot])=>!weighHall||slot!==37).forEach(([slot,id,x,y,z,yaw])=>engine.em.command('hive_static '+[slot,id,x*36,-z*36,y*36,yaw,0].join(' ')));
 document.body.dataset.shiftGalleryCount=String(GALLERY_PLACEMENTS.length-(weighHall?1:0));
}
