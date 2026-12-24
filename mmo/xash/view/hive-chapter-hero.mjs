// Authored native fixture assets, each anchored to a physical BSP foundation.
const sha=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');
export async function loadChapterHero(fs,layout){
 const url='/xash/worlds/'+layout.worldId+'/'+layout.zoneId+'/hero/',m=await fetch(url+'manifest.json').then(r=>{if(!r.ok)throw Error('Отсутствуют объекты главы');return r.json();});
 const keys=Object.keys(layout.heroProps),variants=layout.zoneId==='epilogue'?['order','compromise','residents']:null;
 if(m.version!==1||m.zone!==layout.zoneId||!Array.isArray(m.entries)||m.entries.length!==(variants?keys.length*variants.length:keys.length)||new Set(m.entries.map(e=>e.key+':'+e.condition)).size!==m.entries.length)throw Error('Неверный набор объектов главы');
 const dir='/rodir/valve/models/hive';fs.mkdirTree(dir);
 for(const e of m.entries){
  const f=layout.heroProps[e.key]?.foundation,id='hive_'+layout.zoneId+'_'+String(e.key).toLowerCase()+(e.condition?'_'+e.condition:'');
  if(!f||(variants?!variants.includes(e.condition):e.condition!==null&&e.condition!==undefined)||e.id!==id||e.file!==id+'.mdl'||!Number.isInteger(e.bytes)||e.bytes<244||e.bytes>1048576||!Number.isInteger(e.triangles)||e.triangles<1||e.triangles>1400||!Array.isArray(e.anchor)||e.anchor.length!==3||!/^[a-f0-9]{64}$/.test(e.sha256))throw Error('Неверное размещение объекта');
  const expected=[(f.x[0]+f.x[1])/2,f.y[1]+.12,(f.z[0]+f.z[1])/2];if(e.anchor.some((v,i)=>!Number.isFinite(v)||Math.abs(v-expected[i])>.001))throw Error('Объект вне фундамента');
  const bytes=new Uint8Array(await fetch(url+e.file).then(r=>{if(!r.ok)throw Error('Объект отсутствует');return r.arrayBuffer();}));
  const d=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
  if(bytes.length!==e.bytes||String.fromCharCode(...bytes.slice(0,4))!=='IDST'||d.getInt32(4,true)!==10||d.getInt32(72,true)!==bytes.length||await sha(bytes)!==e.sha256)throw Error('Объект не прошёл сверку');
  const bounds=[88,100].map(o=>[d.getFloat32(o,true),d.getFloat32(o+4,true),d.getFloat32(o+8,true)]);
  if(bounds.flat().some(v=>!Number.isFinite(v)))throw Error('Неверные границы модели');
  fs.writeFile(dir+'/'+e.file,bytes);
 }
 return m.entries;
}
export function activateChapterHero(engine,entries,state=null){
 const placed=entries.filter(e=>!e.condition||e.condition===state?.decisions?.verdict);
 placed.forEach((e,i)=>{const [x,y,z]=e.anchor;engine.em.command('hive_static '+[i,e.id,(x*36).toFixed(3),(-z*36).toFixed(3),(y*36).toFixed(3),0,0].join(' '));});
 engine.em.command('hive_begin');engine.em.command('hive_native_commit');document.body.dataset.chapterHeroCount=String(placed.length);
}
