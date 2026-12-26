// Original Blender records gallery. Only replace stock archive cabinet/commode overlays.
const ROOT='/xash/shift/records-kit/';
const BSP='6b7feb67d24bf173ef5f0911fba161e4083ec87a5eb1367a359181a8dcd191e0';
const SITES=[["hive_r19_records_approach",36,[-623.502,-423.101,115.16],3632,6760,5,1586976,"1fa58c078423369b55931e9fedc02aadb4cb4e295d5e2c17722f19ccb4829708"],["hive_r19_records_stair",18,[-625.734,-28.903,115.16],5304,9744,4,1445656,"3fd4e9d8d8ffbf0c8bc88ae5459a9428b4ae20b07bc3da3d731e9f2a5facb8b5"],["hive_r19_records_rackwall",17,[-451.0,200.04,171.815],4032,7674,4,1358336,"7ff4ac49c832482170a863ee8546009875c59a5b524e596e1d7c4d0c9315e2d8"]];
const hash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const eq=(a,b)=>Array.isArray(a)&&a.length===b.length&&a.every((v,i)=>v===b[i]);
export async function loadShiftRecordsKit(fs,fetcher=globalThis.fetch){
 const m=await fetcher(ROOT+'manifest.json').then(r=>{if(!r.ok)throw Error('Нет набора публичного архива');return r.json();});
 if(m.version!==1||m.prototype!==false||!Array.isArray(m.entries)||m.entries.length!==SITES.length)throw Error('Некорректный набор публичного архива');
 const rows=await Promise.all(m.entries.map(async(e,i)=>{
  const [id,slot,anchor,tri,verts,textures,bytes,sha]=SITES[i];
  if(e.id!==id||e.file!==id+'.mdl'||e.slot!==slot||!eq(e.anchorNative,anchor)||e.bspSha256!==BSP||e.bytes!==bytes||e.triangles!==tri||e.uniqueNativeVertices!==verts||e.textures!==textures||e.sha256!==sha)throw Error('Неверные метаданные публичного архива');
  const raw=new Uint8Array(await fetcher(ROOT+e.file).then(r=>{if(!r.ok)throw Error('Нет модели архива');return r.arrayBuffer();})),d=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
  if(raw.length!==bytes||String.fromCharCode(...raw.slice(0,4))!=='IDST'||d.getInt32(4,true)!==10||d.getInt32(72,true)!==bytes||await hash(raw)!==sha||d.getInt32(140,true)!==1||d.getInt32(164,true)!==1||d.getInt32(180,true)!==textures||d.getInt32(204,true)<1||d.getInt32(204,true)>12)throw Error('Неверные байты модели архива');
  const bounds=[88,100].map(o=>[d.getFloat32(o,true),d.getFloat32(o+4,true),d.getFloat32(o+8,true)]);
  if(bounds.flat().some(v=>!Number.isFinite(v)||Math.abs(v)>270)||bounds[0].some((v,j)=>bounds[1][j]-v<=.001))throw Error('Неверные границы набора архива');
  return {e,raw};
 }));
 fs.mkdirTree('/rodir/valve/models/hive');for(const {e,raw} of rows)fs.writeFile('/rodir/valve/models/hive/'+e.file,raw);
 return rows.map(x=>x.e);
}
export function activateShiftRecordsKit(engine,entries){
 if(!entries||entries.length!==SITES.length)throw Error('Публичный архив не готов');
 for(const e of entries)engine.em.command('hive_static '+[e.slot,e.id,...e.anchorNative.map(v=>v.toFixed(3)),0,0].join(' '));
 document.body.dataset.shiftR19RecordsCount=String(entries.length);
}
