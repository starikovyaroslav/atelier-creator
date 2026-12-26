// Original Blender service-gallery kit. Independent native assets verified
// before mount; R15 restores archive slot7; three service-local stock overlays 19/20/21 replaced.
const ROOT='/xash/shift/service-kit/';
const BSP='5f5adacdf02de710e69715978cb7160fd1800d841a316ccb8923a40571c215a5';
const SITES=[["hive_r14_service_arch_spans",21,[451.8,43.2,399.6],3036,6624,1305088,"4bd6f787fbb02858cc400ab457af58e5a6e1cc6e2c806006b2c28872bb7e9a1e"],["hive_r14_service_wall_bays",19,[641.52,-108.0,117.0],3696,7124,1335304,"43a1cbd1c6b05ac2b6a4849193d1eba174c2d152b233c807ed1ea69d6f3d9c85"],["hive_r14_service_signal_gantry",20,[504.0,198.0,151.2],1796,3572,1192892,"ae4d2555e837a1f30e610d1d2b82281d6ccc9a5fa1b41d7d6c82bf4a7af9d3fb"]];
const hash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const eq=(a,b)=>Array.isArray(a)&&a.length===b.length&&a.every((v,i)=>v===b[i]);
export async function loadShiftServiceKit(fs,fetcher=globalThis.fetch){
 const m=await fetcher(ROOT+'manifest.json').then(r=>{if(!r.ok)throw Error('Нет набора сигнальной галереи');return r.json();});
 if(m.version!==1||m.prototype!==false||!Array.isArray(m.entries)||m.entries.length!==SITES.length)throw Error('Некорректный набор сигнальной галереи');
 const checked=await Promise.all(m.entries.map(async(e,i)=>{
  const [id,slot,anchor,tri,verts,bytes,sha]=SITES[i];
  if(e.id!==id||e.file!==id+'.mdl'||e.slot!==slot||!eq(e.anchorNative,anchor)||e.bspSha256!==BSP||e.bytes!==bytes||e.triangles!==tri||e.uniqueNativeVertices!==verts||e.sha256!==sha)throw Error('Несоответствие архитектуры сигнальной галереи');
  const raw=new Uint8Array(await fetcher(ROOT+e.file).then(r=>{if(!r.ok)throw Error('Нет модели сигнальной галереи');return r.arrayBuffer();})),d=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
  if(raw.length!==bytes||String.fromCharCode(...raw.slice(0,4))!=='IDST'||d.getInt32(4,true)!==10||d.getInt32(72,true)!==bytes||await hash(raw)!==sha||d.getInt32(140,true)!==1||d.getInt32(164,true)!==1||d.getInt32(180,true)!==4||d.getInt32(204,true)<1||d.getInt32(204,true)>12)throw Error('Неверные байты модели галереи');
  const bounds=[88,100].map(o=>[d.getFloat32(o,true),d.getFloat32(o+4,true),d.getFloat32(o+8,true)]);
  if(bounds.flat().some(v=>!Number.isFinite(v)||Math.abs(v)>270)||bounds[0].some((v,j)=>bounds[1][j]-v<=.001))throw Error('Неверные границы архитектуры');
  return {e,raw};
 }));
 fs.mkdirTree('/rodir/valve/models/hive');for(const {e,raw} of checked)fs.writeFile('/rodir/valve/models/hive/'+e.file,raw);
 return checked.map(x=>x.e);
}
export function activateShiftServiceKit(engine,entries){
 if(!entries||entries.length!==SITES.length)throw Error('Набор сигнальной галереи не готов');
 for(const e of entries)engine.em.command('hive_static '+[e.slot,e.id,...e.anchorNative.map(v=>v.toFixed(3)),0,0].join(' '));
 document.body.dataset.shiftR14KitCount=String(entries.length);
}
