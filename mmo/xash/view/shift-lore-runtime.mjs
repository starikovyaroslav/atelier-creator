// Original project art and in-world administrative signage. Only mounted
// with reconstruction=1, not enabled on the stable campaign route.
const original={
 hive_aquila_large:'art_25.mdl',hive_aquila_gantry:'art_24.mdl',hive_reliquary:'art_12.mdl',
 hive_cargo:'art_00.mdl',hive_generator:'art_06.mdl'
};
const ids=Object.freeze([...Object.keys(original),'hive_banner','hive_decree']);
export const SHIFT_LORE_PLACEMENTS=Object.freeze([
 ['hive_aquila_large',0,6.22,-7.10,0],['hive_aquila_gantry',0,6.13,11.66,0],
 ['hive_decree',0,7.30,-7.18,0],
 ['hive_banner',-4.85,3.48,-7.13,0],['hive_banner',4.85,3.48,-7.13,0],
 ['hive_banner',-6.10,1.63,14.65,90],['hive_banner',6.10,1.63,14.65,-90],
 ['hive_reliquary',-6.18,1.16,16.68,90],['hive_reliquary',6.18,1.16,16.68,-90],
 ['hive_cargo',-16.0,.15,17.75,0],['hive_generator',17.05,.16,14.42,0],
 ['hive_cargo',5.18,.22,21.55,90],['hive_cargo',14.65,.15,-11.9,90],
 ['hive_cargo',14.65,.15,-20.3,90]
]);
const sha=v=>/^[a-f0-9]{64}$/.test(v);
export async function loadShiftLore(fs){
 const base='/xash/shift/lore/',m=await fetch(base+'manifest.json').then(r=>{if(!r.ok)throw Error('Нет оригинального художественного пакета');return r.json();});
 if(m.version!==1||m.entries?.length!==ids.length||new Set(m.entries.map(e=>e.id)).size!==ids.length||!m.entries.every(e=>ids.includes(e.id)))throw Error('Неверный художественный пакет');
 for(const e of m.entries){
  const s=e.source;
  if(e.file!==e.id+'.mdl'||!Number.isInteger(e.bytes)||e.bytes<244||e.bytes>1048576||!sha(e.sha256))throw Error('Метаданные модели');
  if(original[e.id]){
    if(s?.kind!=='original-native-art'||s.file!==original[e.id]||s.sha256!==e.sha256)throw Error('Источник модели');
  }else if(s?.kind!=='original-story-graphic'||s.icon!=='mmo/client/models/aquila.png'||!sha(s.iconSha256)||!sha(s.clothSha256))throw Error('Источник символики');
  const b=new Uint8Array(await fetch(base+e.file).then(r=>{if(!r.ok)throw Error('Нет модели');return r.arrayBuffer();})),v=new DataView(b.buffer),hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),c=>c.toString(16).padStart(2,'0')).join('');
  if(b.length!==e.bytes||String.fromCharCode(...b.slice(0,4))!=='IDST'||v.getInt32(4,true)!==10||v.getInt32(72,true)!==b.length||v.getInt32(140,true)!==1||v.getInt32(164,true)!==1||hash!==e.sha256)throw Error('Художественная модель не прошла сверку');
  fs.writeFile('/rodir/valve/models/hive/'+e.file,b);
 }
}
export function activateShiftLore(engine,industrial=false){
 const placements=industrial?SHIFT_LORE_PLACEMENTS.slice(0,11):SHIFT_LORE_PLACEMENTS;
 placements.forEach(([id,x,y,z,yaw],i)=>engine.em.command('hive_static '+[i+24,id,x*36,-z*36,y*36,yaw,0].join(' ')));
 document.body.dataset.shiftLoreCount=String(placements.length);
}
