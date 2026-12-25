// R9 original native visual-only water depot east facade and entry endcaps.
// Real V47 physical hulls and native trace/role/quest data remain sole authority.
// Fixed Arrakis slots42,43 preserve native visibility at distance; no state.
const ROOT='/xash/worlds/arrakis/basin/water-depot/';
const BSP='ddde2a2bc3e2e26876976abded779e1835d25a7b9c2ddf41c41198d11ae4c4d3';
const SITES=[['east',[-211.68,-954,115.2],5584,8680,7],['entry',[-468,-1121.76,151.2],1184,2528,2]];
const digest=async raw=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',raw)),v=>v.toString(16).padStart(2,'0')).join('');
export async function prepareWaterDepot(fs,fetcher=globalThis.fetch){
 const m=await fetcher(ROOT+'manifest.json').then(r=>{if(!r.ok)throw Error('Нет проверенной архитектуры водного пункта');return r.json();});
 if(m?.version!==1||m.prototype!==false||!Array.isArray(m.entries)||m.entries.length!==2||new Set(m.entries.map(e=>e.sha256)).size!==2)throw Error('Некорректный комплект водного пункта');
 const dir='/rodir/valve/models/hive';fs.mkdirTree(dir);
 return Promise.all(m.entries.map(async(e,i)=>{const [key,anchor,tri,verts,parts]=SITES[i],id='hive_arrakis_r9_water_'+key;
  if(e.id!==id||e.file!==id+'.mdl'||e.slot!==42+i||e.bspSha256!==BSP||!Array.isArray(e.anchorNative)||e.anchorNative.length!==3||e.anchorNative.some((v,j)=>!Number.isFinite(v)||v!==anchor[j])||!Number.isInteger(e.bytes)||e.bytes<244||e.bytes>2097152||e.triangles!==tri||e.uniqueNativeVertices!==verts||!/^[a-f0-9]{64}$/.test(e.sha256))throw Error('Архитектура не соответствует месту установки');
  const raw=new Uint8Array(await fetcher(ROOT+e.file).then(r=>{if(!r.ok)throw Error('Нет ресурса водного пункта '+id);return r.arrayBuffer();})),d=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
  if(raw.length!==e.bytes||String.fromCharCode(...raw.slice(0,4))!=='IDST'||d.getInt32(4,true)!==10||d.getInt32(72,true)!==raw.length||await digest(raw)!==e.sha256)throw Error('Неверные байты архитектуры');
  if(d.getInt32(140,true)!==1||d.getInt32(164,true)!==1||d.getInt32(180,true)!==4||d.getInt32(204,true)!==parts)throw Error('Архитектура не статическая');
  const bounds=[88,100].map(o=>[d.getFloat32(o,true),d.getFloat32(o+4,true),d.getFloat32(o+8,true)]);if(bounds.flat().some(v=>!Number.isFinite(v)||Math.abs(v)>270)||bounds[0].some((v,j)=>bounds[1][j]-v<=.001))throw Error('Неверные границы водного пункта');fs.writeFile(dir+'/'+e.file,raw);return e;
 }));
}
export function createWaterDepot(entries,body){
 const ids=new Map(entries.map(e=>[e.file,e])),loaded=new Set;let frames=0;body.dataset.arrakisWaterDepot='pending';body.dataset.arrakisWaterDepotLoaded='0';body.dataset.arrakisWaterDepotFrames='0';body.dataset.arrakisWaterDepotCommands='0';
 return{draw(command){for(const e of entries)command('hive_actor '+[e.slot,e.id,...e.anchorNative.map(v=>v.toFixed(3)),0,0].join(' '));frames++;body.dataset.arrakisWaterDepotFrames=String(frames);body.dataset.arrakisWaterDepotCommands=String(frames*entries.length);},observe(line){const m=/(?:^|\s)HIVE_ACTOR_LOADED models\/hive\/(hive_arrakis_r9_water_[a-z]+\.mdl)(?:\s|$)/.exec(line);if(!m||!ids.has(m[1]))return false;loaded.add(m[1]);body.dataset.arrakisWaterDepotLoaded=String(loaded.size);if(loaded.size===entries.length)body.dataset.arrakisWaterDepot='loaded';return true;}};
}
