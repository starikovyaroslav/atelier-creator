// Original feathered source-fixture scattering sprite, Shift reconstruction only.
const authorityScatterDigest=async data=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),x=>x.toString(16).padStart(2,'0')).join('');
export function validateAuthorityScatter(bytes,m){
 if(!m||m.version!==1||m.file!=='authority_scatter.spr'||m.width!==128||m.height!==256||m.bytes!==33598||!(/^[a-f0-9]{64}$/).test(m.sha256)||bytes.length!==m.bytes)return false;
 const d=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
 return String.fromCharCode(...bytes.slice(0,4))==='IDSP'&&d.getInt32(4,true)===2&&d.getInt32(8,true)===2&&d.getInt32(12,true)===2&&d.getInt32(20,true)===128&&d.getInt32(24,true)===256&&d.getInt32(28,true)===1&&d.getUint16(40,true)===256&&d.getInt32(810,true)===0&&d.getInt32(822,true)===128&&d.getInt32(826,true)===256;
}
export async function loadAuthorityScatter(fs){
 const url='/xash/shift/r21-fx/';const m=await fetch(url+'manifest.json').then(r=>{if(!r.ok)throw Error('Световые эффекты Атриума недоступны');return r.json();});const res=await fetch(url+'authority_scatter.spr');if(!res.ok)throw Error('Световая пыль недоступна');const bytes=new Uint8Array(await res.arrayBuffer());
 if(!validateAuthorityScatter(bytes,m)||await authorityScatterDigest(bytes)!==m.sha256)throw Error('Световая пыль не прошла сверку');const dir='/rodir/valve/sprites/hive';fs.mkdirTree(dir);const path=dir+'/authority_scatter.spr';fs.writeFile(path,bytes);if(await authorityScatterDigest(fs.readFile(path))!==m.sha256)throw Error('Световая пыль не смонтирована точно');document.body.dataset.authorityScatter='verified-native';
}
