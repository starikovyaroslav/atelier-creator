// Presentation only. The original model is mounted in native VFS and
// shown by the SDK from the actual camera; never awards a permit.
const sha=async data=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),x=>x.toString(16).padStart(2,'0')).join('');
export function validatePermitModel(m,bytes){
 if(!m||m.version!==1||m.file!=='atrium_permit.mdl'||!/^[a-f0-9]{64}$/.test(m.sha256)||!Number.isInteger(m.bytes)||m.bytes<244||m.bytes>1024*1024||bytes.length!==m.bytes||!Number.isInteger(m.triangles)||m.triangles<1||m.triangles>1800||!Array.isArray(m.bounds)||m.bounds.length!==2||m.bounds.some(a=>!Array.isArray(a)||a.length!==3||!a.every(Number.isFinite)))return false;
 const d=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
 if(String.fromCharCode(...bytes.slice(0,4))!=='IDST'||d.getInt32(4,true)!==10||d.getInt32(72,true)!==m.bytes)return false;
 return m.bounds.every((a,i)=>a.every((v,k)=>Math.abs(v-d.getFloat32((i?100:88)+4*k,true))<.001))&&m.bounds[0][0]>0&&m.bounds[1][0]<30&&m.bounds[1][2]<1;
}
export async function loadArrivalPermit(fs){
 const url='/xash/atrium/permit/';const m=await fetch(url+'manifest.json').then(r=>{if(!r.ok)throw Error('Модель пропуска недоступна');return r.json();});
 const res=await fetch(url+'atrium_permit.mdl');if(!res.ok)throw Error('Модель пропуска недоступна');
 const bytes=new Uint8Array(await res.arrayBuffer());
 if(!validatePermitModel(m,bytes)||await sha(bytes)!==m.sha256)throw Error('Модель пропуска не прошла сверку');
 const dir='/rodir/valve/models/hive';fs.mkdirTree(dir);fs.writeFile(dir+'/atrium_permit.mdl',bytes);
}
