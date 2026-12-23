// Original sprite, validated before mounting in the native engine VFS.
// Effects are rendered in world space by Xash3D, never DOM overlays.
const sha=async data=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),x=>x.toString(16).padStart(2,'0')).join('');
export function validateSteam(bytes,m){
 if(!m||m.version!==1||m.file!=='atrium_steam.spr'||m.size!==64||m.bytes!==4926||!/^[a-f0-9]{64}$/.test(m.sha256)||bytes.length!==m.bytes)return false;
 const d=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
 return String.fromCharCode(...bytes.slice(0,4))==='IDSP'&&d.getInt32(4,true)===2&&d.getInt32(8,true)===2&&d.getInt32(12,true)===2&&d.getInt32(20,true)===64&&d.getInt32(24,true)===64&&d.getInt32(28,true)===1&&d.getUint16(40,true)===256&&d.getInt32(810,true)===0&&d.getInt32(822,true)===64&&d.getInt32(826,true)===64;
}
export async function loadAtriumFx(fs){
 const url='/xash/atrium/fx/';
 const m=await fetch(url+'manifest.json').then(r=>{if(!r.ok)throw Error('Эффекты Атриума недоступны');return r.json();});
 const res=await fetch(url+'atrium_steam.spr');if(!res.ok)throw Error('Нативный пар недоступен');
 const bytes=new Uint8Array(await res.arrayBuffer());
 if(!validateSteam(bytes,m)||await sha(bytes)!==m.sha256)throw Error('Нативный пар не прошёл сверку');
 const dir='/rodir/valve/sprites/hive';fs.mkdirTree(dir);fs.writeFile(dir+'/atrium_steam.spr',bytes);
}
