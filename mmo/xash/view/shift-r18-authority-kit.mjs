// Original three Blender structural bays, source-backed old native solid
// cladding, replacing only stock decorative hanging overlays 10/11/12.
// Native physical hull, actual lamp surfaces and all story slots unchanged.
const ROOT='/xash/shift/authority-kit/';
const BSP='6b7feb67d24bf173ef5f0911fba161e4083ec87a5eb1367a359181a8dcd191e0';
const SITES=[["hive_r18_authority_entry",10,[0.0,-641.469,269.225],3980,7522,765984,"ba2095090e91f44409cb9003c2dc76b03ca29e14843cafdf30895cb60c240c76"],["hive_r18_authority_plaza",11,[0.008,-370.069,276.29],4240,7992,784964,"4626427389ac3df8975a1287a362ade70760e4aa1eed2b349cabad95c966036e"],["hive_r18_authority_registrar",12,[0.309,15.331,277.1],4700,8824,818544,"a0037ef527cce0b1d2caf833f517776e7400b95848f96fba3c82d620df932f55"]];
const hash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const eq=(a,b)=>Array.isArray(a)&&a.length===b.length&&a.every((v,i)=>v===b[i]);
export async function loadShiftAuthorityKit(fs,fetcher=globalThis.fetch){
 const m=await fetcher(ROOT+'manifest.json').then(r=>{if(!r.ok)throw Error('Нет архитектуры сектора');return r.json();});
 if(m.version!==1||m.prototype!==false||!Array.isArray(m.entries)||m.entries.length!==SITES.length)throw Error('Некорректная архитектура сектора');
 const rows=await Promise.all(m.entries.map(async(e,i)=>{
  const [id,slot,anchor,tri,verts,bytes,sha]=SITES[i];
  if(e.id!==id||e.file!==id+'.mdl'||e.slot!==slot||!eq(e.anchorNative,anchor)||e.bspSha256!==BSP||e.bytes!==bytes||e.triangles!==tri||e.uniqueNativeVertices!==verts||e.sha256!==sha)throw Error('Несоответствие архитектуры сектора');
  const raw=new Uint8Array(await fetcher(ROOT+e.file).then(r=>{if(!r.ok)throw Error('Нет модели архитектуры');return r.arrayBuffer();})),d=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
  if(raw.length!==bytes||String.fromCharCode(...raw.slice(0,4))!=='IDST'||d.getInt32(4,true)!==10||d.getInt32(72,true)!==bytes||await hash(raw)!==sha||d.getInt32(140,true)!==1||d.getInt32(164,true)!==1||d.getInt32(180,true)!==7||d.getInt32(204,true)<1||d.getInt32(204,true)>12)throw Error('Неверные байты архитектуры сектора');
  const bounds=[88,100].map(o=>[d.getFloat32(o,true),d.getFloat32(o+4,true),d.getFloat32(o+8,true)]);
  if(bounds.flat().some(v=>!Number.isFinite(v)||Math.abs(v)>270)||bounds[0].some((v,j)=>bounds[1][j]-v<=.001))throw Error('Неверные границы архитектуры сектора');
  return{e,raw};
 }));
 fs.mkdirTree('/rodir/valve/models/hive');for(const {e,raw} of rows)fs.writeFile('/rodir/valve/models/hive/'+e.file,raw);return rows.map(x=>x.e);
}
export function activateShiftAuthorityKit(engine,entries){
 if(!entries||entries.length!==SITES.length)throw Error('Архитектура сектора не готова');
 for(const e of entries)engine.em.command('hive_static '+[e.slot,e.id,...e.anchorNative.map(v=>v.toFixed(3)),0,0].join(' '));
 document.body.dataset.shiftR18AuthorityCount=String(entries.length);
}
