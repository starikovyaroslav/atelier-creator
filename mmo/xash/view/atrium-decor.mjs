// Original authored, non-interactive decor kit; supports are outside swept
// player routes. Verify model identity and placement before native mount.
import layout from './atrium-decor-layout.json' with {type:'json'};
const IDS=['atrium_banner','atrium_lantern','atrium_carriage'];
const sha=async data=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),x=>x.toString(16).padStart(2,'0')).join('');
export function validateDecor(m){
 if(!m||m.version!==1||!Array.isArray(m.entries)||m.entries.length!==IDS.length||new Set(m.entries.map(e=>e.id)).size!==IDS.length||!Array.isArray(m.placements)||m.placements.length!==layout.placements.length)return false;
 if(!m.entries.every(e=>IDS.includes(e.id)&&e.file===e.id+'.mdl'&&/^[a-f0-9]{64}$/.test(e.sha256)&&Number.isInteger(e.bytes)&&e.bytes>=244&&e.bytes<=1024*1024&&Number.isInteger(e.triangles)&&e.triangles>0&&e.triangles<=1800&&Array.isArray(e.bounds)&&e.bounds.length===2&&e.bounds.every(a=>Array.isArray(a)&&a.length===3&&a.every(Number.isFinite))&&e.bounds[0].every((v,i)=>v<=e.bounds[1][i])))return false;
 return m.placements.every((p,i)=>{
  const a=layout.placements[i];return p.id===a.id&&p.model===a.model&&p.nativeYaw===a.nativeYaw&&Array.isArray(p.anchor)&&p.anchor.length===3&&p.anchor.every((v,k)=>Number.isFinite(v)&&Math.abs(v-a.anchor[k])<.001);
 });
}
export async function loadAtriumDecor(fs){
 const url='/xash/atrium/decor/';
 const m=await fetch(url+'manifest.json').then(r=>{if(!r.ok)throw Error('Декор Атриума не найден');return r.json();});
 if(!validateDecor(m))throw Error('Декор Атриума не прошёл сверку размещения');
 const dir='/rodir/valve/models/hive';fs.mkdirTree(dir);
 for(const e of m.entries){
  const res=await fetch(url+e.file);if(!res.ok)throw Error('Модель '+e.id+' недоступна');
  const bytes=new Uint8Array(await res.arrayBuffer());
  if(bytes.length!==e.bytes||String.fromCharCode(...bytes.slice(0,4))!=='IDST'||await sha(bytes)!==e.sha256)throw Error('Модель '+e.id+' не прошла сверку');
  const d=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
  if(d.getInt32(4,true)!==10||d.getInt32(72,true)!==e.bytes||e.bounds.some((a,i)=>a.some((n,k)=>Math.abs(n-d.getFloat32((i?100:88)+4*k,true))>.001)))throw Error('Некорректные границы декора '+e.id);
  fs.writeFile(dir+'/'+e.file,bytes);
 }
 return m.placements;
}
export function activateAtriumDecor(engine,placements){
 placements.forEach((p,i)=>{
  const [x,y,z]=p.anchor;engine.em.command('hive_static '+[i+2,p.model,(x*36).toFixed(3),(-z*36).toFixed(3),(y*36).toFixed(3),p.nativeYaw,0].join(' '));
 });
 document.body.dataset.atriumDecorCount=String(placements.length);
}
