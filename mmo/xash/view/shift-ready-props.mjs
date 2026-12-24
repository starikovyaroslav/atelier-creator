// Isolated source-verified CC0 studio prop overlay. Anchors deliberately
// mounted against sealed walls/ceilings; decorative, no gameplay collision.
const ids=['ph_gate','ph_cabinet','ph_hanging','ph_sconce','ph_pipe','ph_valve'];
export const READY_PROP_PLACEMENTS=Object.freeze([
 ['ph_gate',-4.6,0,-7.65,0],['ph_gate',4.6,0,-7.65,0],
 ['ph_hanging',0,7.35,20.8,0],['ph_hanging',0,7.35,11.3,0],['ph_hanging',0,7.35,3.2,0],
 ['ph_sconce',-6.24,4.4,13.7,90],['ph_sconce',6.24,4.4,13.7,-90],
 ['ph_sconce',-6.24,4.4,5.5,90],['ph_sconce',6.24,4.4,5.5,-90],
 ['ph_cabinet',-16.95,3,-4.8,90],['ph_cabinet',-16.95,3,-1.6,90],
 ['ph_pipe',17.5,3.3,1.6,0],['ph_pipe',17.5,5.2,1.6,0],['ph_valve',17.35,1.35,1.6,-90]
]);
export const RECONSTRUCTION_READY_PROP_PLACEMENTS=Object.freeze([
 ['ph_gate',-4.6,0,-7.65,0],['ph_gate',4.6,0,-7.65,0],
 ['ph_hanging',0,5.95,19.1,0],['ph_hanging',0,5.65,11.8,0],['ph_hanging',0,6.30,3.2,0],
 ['ph_sconce',-6.24,4.4,12.8,90],['ph_sconce',6.24,4.4,12.8,-90],
 ['ph_sconce',-6.24,4.4,5.5,90],['ph_sconce',6.24,4.4,5.5,-90],
 ['ph_cabinet',-16.95,3,-4.8,90],['ph_cabinet',-16.95,3,-1.6,90],
 ['ph_pipe',17.5,3.3,1.6,0],['ph_pipe',17.5,5.2,1.6,0],['ph_valve',17.35,1.35,1.6,-90]
]);
export async function loadShiftReadyProps(fs){
 const base='/xash/shift/ready-props/',m=await fetch(base+'manifest.json').then(r=>{if(!r.ok)throw Error('Нет пакета CC0 объектов');return r.json();});
 if(m.version!==1||m.entries?.length!==ids.length||new Set(m.entries.map(e=>e.id)).size!==ids.length||!m.entries.every(e=>ids.includes(e.id)))throw Error('Неверный набор CC0 объектов');
 await Promise.all(m.entries.map(async e=>{
  if(e.file!==e.id+'.mdl'||e.license!=='CC0'||!/^https:\/\/polyhaven\.com\/a\/[A-Za-z0-9_]+$/.test(e.source)||!Number.isInteger(e.bytes)||e.bytes<244||e.bytes>1048576||!/^[a-f0-9]{64}$/.test(e.sha256))throw Error('Неверные метаданные объекта');
  const b=new Uint8Array(await fetch(base+e.file).then(r=>{if(!r.ok)throw Error('Нет объекта');return r.arrayBuffer();})),v=new DataView(b.buffer),hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),c=>c.toString(16).padStart(2,'0')).join('');
  if(b.length!==e.bytes||String.fromCharCode(...b.slice(0,4))!=='IDST'||v.getInt32(4,true)!==10||v.getInt32(72,true)!==b.length||v.getInt32(140,true)!==1||v.getInt32(164,true)!==1||hash!==e.sha256)throw Error('Модель CC0 не прошла сверку');
  fs.writeFile('/rodir/valve/models/hive/'+e.file,b);
 }));
 return true;
}
export function activateShiftReadyProps(engine,reconstruction=false,qaOnly=null){
 const authored=reconstruction?RECONSTRUCTION_READY_PROP_PLACEMENTS:READY_PROP_PLACEMENTS;
 const placements=qaOnly==='none'?[]:ids.includes(qaOnly)?authored.filter(p=>p[0]===qaOnly):authored;
 placements.forEach(([id,x,y,z,yaw],i)=>engine.em.command('hive_static '+[i+8,id,x*36,-z*36,y*36,yaw,0].join(' ')));
 document.body.dataset.shiftReadyPropsCount=String(placements.length);
}
