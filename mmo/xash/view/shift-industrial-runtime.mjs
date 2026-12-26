// Actual official CC0 Poly Haven derivative assets, with separate explicit
// opt-in native placement and fixed reserved slot range (38..46).
const sources={ph_saint:'gothic_statue',ph_cart:'industrial_storage_cart',ph_barrel:'barrel_03'};
export const SHIFT_INDUSTRIAL_PLACEMENTS=Object.freeze([
 ['ph_saint',-4.76,.84,-6.26,0],
 ['ph_cart',5.16,.22,21.55,0],['ph_cart',16.30,0,10.77,0],
 ['ph_cart',14.65,.15,-11.90,0],['ph_cart',14.65,.15,-20.30,0],
 ['ph_barrel',16.85,0,12.25,0],['ph_barrel',6.02,.22,22.35,0],
 ['ph_barrel',16.0,.15,-11.90,0],['ph_barrel',16.0,.15,-20.30,0]
]);
export async function loadShiftIndustrial(fs){
 const base='/xash/shift/industrial/',m=await fetch(base+'manifest.json').then(r=>{if(!r.ok)throw Error('Нет набора промышленных объектов');return r.json()});
 const ids=Object.keys(sources);
 if(m.version!==1||m.entries?.length!==ids.length||new Set(m.entries.map(e=>e.id)).size!==ids.length||!m.entries.every(e=>ids.includes(e.id)))throw Error('Неверный набор промышленных объектов');
 await Promise.all(m.entries.map(async e=>{
  if(e.file!==e.id+'.mdl'||e.license!=='CC0'||e.source!=='https://polyhaven.com/a/'+sources[e.id]||!Number.isInteger(e.bytes)||e.bytes<244||e.bytes>1048576||!/^[a-f0-9]{64}$/.test(e.sha256))throw Error('Метаданные промышленного объекта');
  const b=new Uint8Array(await fetch(base+e.file).then(r=>{if(!r.ok)throw Error('Нет объекта');return r.arrayBuffer()})),v=new DataView(b.buffer),hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),c=>c.toString(16).padStart(2,'0')).join('');
  if(b.length!==e.bytes||String.fromCharCode(...b.slice(0,4))!=='IDST'||v.getInt32(4,true)!==10||v.getInt32(72,true)!==b.length||v.getInt32(140,true)!==1||v.getInt32(164,true)!==1||hash!==e.sha256)throw Error('Промышленный объект не прошёл сверку');
  fs.writeFile('/rodir/valve/models/hive/'+e.file,b);
 }));
}
export function activateShiftIndustrial(engine,weighHall=false){
 SHIFT_INDUSTRIAL_PLACEMENTS.forEach(([id,x,y,z,yaw],i)=>{
  if(weighHall&&[41,42,45,46].includes(38+i))return;
  engine.em.command('hive_static '+[38+i,id,x*36,-z*36,y*36,yaw,0].join(' '));
 });
 document.body.dataset.shiftIndustrialCount=String(SHIFT_INDUSTRIAL_PLACEMENTS.length-(weighHall?4:0));
}
