// Art-pass fixture cladding, tightly anchored to existing physical brush
// foundations and using the actual native static actor renderer.
import layout from './shift-vii-layout.json' with {type:'json'};
const props={clerk:{x:[-2.4,2.4],z:[-.8,.2],y:[0,1.15]},...Object.fromEntries(Object.entries(layout.heroProps).map(([id,p])=>[id,p.foundation]))};
const fmt=n=>Number(n).toFixed(3);
export async function loadShiftHero(fs){
 const base='/xash/shift/hero/',m=await fetch(base+'manifest.json').then(r=>{if(!r.ok)throw Error('Нет моделей оформления Смены VII');return r.json();});
 if(m.version!==1||!Array.isArray(m.entries)||m.entries.length!==6||new Set(m.entries.map(e=>e.key)).size!==6)throw Error('Неверный набор объектов');
 const dir='/rodir/valve/models/hive';fs.mkdirTree(dir);
 await Promise.all(m.entries.map(async e=>{
  const f=props[e.key],id='shift_hero_'+e.key;
  if(!f||e.id!==id||e.file!==id+'.mdl'||!Number.isInteger(e.bytes)||e.bytes<244||e.bytes>1048576||!Number.isInteger(e.triangles)||e.triangles<1||e.triangles>1600||!Array.isArray(e.anchor)||e.anchor.length!==3||!/^[a-f0-9]{64}$/.test(e.sha256))throw Error('Некорректный объект Смены VII');
  const expected=[(f.x[0]+f.x[1])/2,f.y[1]+.15,(f.z[0]+f.z[1])/2];if(e.anchor.some((v,i)=>!Number.isFinite(v)||Math.abs(v-expected[i])>.001))throw Error('Объект вне фундамента');
  const bytes=new Uint8Array(await fetch(base+e.file).then(r=>{if(!r.ok)throw Error('Нет модели');return r.arrayBuffer();})),hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join(''),d=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
  if(bytes.length!==e.bytes||String.fromCharCode(...bytes.slice(0,4))!=='IDST'||d.getInt32(4,true)!==10||d.getInt32(72,true)!==bytes.length||hash!==e.sha256)throw Error('Модель не прошла сверку');
  fs.writeFile(dir+'/'+e.file,bytes);
 }));
 return m.entries;
}
export function activateShiftHero(engine,entries){
 for(const [i,e] of entries.entries()){const [x,y,z]=e.anchor;engine.em.command('hive_static '+[i+2,e.id,fmt(x*36),fmt(-z*36),fmt(y*36),0,0].join(' '));}
 document.body.dataset.shiftHeroCount=String(entries.length);
}
