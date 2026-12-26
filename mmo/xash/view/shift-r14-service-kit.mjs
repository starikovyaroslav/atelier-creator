// R22 original Signal Cathedral architecture. Preserve established active service slots 21/19/20; slot7 archive hero unchanged. All exact bytes/texture counts/bodyparts/bounds checked before mounting.
const ROOT='/xash/shift/service-kit/';
const BSP='b89c3124350efe279c63143b54b7786784a23f8ac661e0f2abe8e6534000d121';
const SITES=[["hive_r14_service_arch_spans",21,[451.8,43.2,399.6],6664,14430,750856,"e1613c991a82367dc8224a91088540b713c862d84db1efe2d501640427cce6c7",3,12,[[-206.28001403808594,-190.62001037597656,-137.16000366210938],[210.6000518798828,189.71998596191406,179.27999877929688]]],["hive_r14_service_wall_bays",19,[641.52,-108.0,117.0],5312,9814,926840,"b92c3dfe9a4f0268c46477370cdeeada05878081a800db167007a9586da2f10c",8,8,[[-9.504009246826172,-194.4000244140625,-100.44000244140625],[9.900043487548828,185.04000854492188,100.07998657226562]]],["hive_r14_service_signal_gantry",20,[504.0,198.0,151.2],3876,7582,764892,"d7cf6a80c149f0990a80b1c1297e5a8e007fbcb7e60cb5621a9badb96e894a5c",7,7,[[-247.6800079345703,-318.6000061035156,-127.80000305175781],[119.15998077392578,78.29998779296875,158.7622528076172]]]];
const hash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const eq=(a,b)=>Array.isArray(a)&&a.length===b.length&&a.every((v,i)=>v===b[i]);
export async function loadShiftServiceKit(fs,fetcher=globalThis.fetch){
 const m=await fetcher(ROOT+'manifest.json').then(r=>{if(!r.ok)throw Error('Нет набора сигнальной галереи');return r.json();});
 if(m.version!==1||m.prototype!==false||!Array.isArray(m.entries)||m.entries.length!==SITES.length)throw Error('Некорректный набор сигнальной галереи');
 const checked=await Promise.all(m.entries.map(async(e,i)=>{
  const [id,slot,anchor,tri,verts,bytes,sha,textures,parts,exactBounds]=SITES[i];
  if(e.id!==id||e.file!==id+'.mdl'||e.slot!==slot||!eq(e.anchorNative,anchor)||e.bspSha256!==BSP||e.bytes!==bytes||e.triangles!==tri||e.uniqueNativeVertices!==verts||e.sha256!==sha||e.textures!==textures)throw Error('Несоответствие архитектуры сигнальной галереи');
  const raw=new Uint8Array(await fetcher(ROOT+e.file).then(r=>{if(!r.ok)throw Error('Нет модели сигнальной галереи');return r.arrayBuffer();})),d=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
  if(raw.length!==bytes||String.fromCharCode(...raw.slice(0,4))!=='IDST'||d.getInt32(4,true)!==10||d.getInt32(72,true)!==bytes||await hash(raw)!==sha||d.getInt32(140,true)!==1||d.getInt32(164,true)!==1||d.getInt32(180,true)!==textures||d.getInt32(204,true)!==parts||parts<1||parts>12)throw Error('Неверные байты модели галереи');
  const bounds=[88,100].map(o=>[d.getFloat32(o,true),d.getFloat32(o+4,true),d.getFloat32(o+8,true)]);
  if(bounds.some((v,i)=>!eq(v,exactBounds[i]))||bounds[0].some((v,j)=>bounds[1][j]-v<=.001))throw Error('Неверные границы архитектуры');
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
