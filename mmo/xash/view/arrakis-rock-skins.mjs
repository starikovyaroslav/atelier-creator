// R7 original six visual-only native rock skins fit exact V5 physical BSP.
// Fixed dynamic slots avoid persistent static actors' hard 1600-unit distance
// cutoff (which would expose the underlying plain physical base at distance).
// Native renderer still handles visibility; no state, reward, interaction or
// physics authority. Exactly six fixed draw commands per chapter renderer frame.
const ROCK_SKIN_ROOT='/xash/worlds/arrakis/basin/rocks/';
const ROCK_SKIN_BSP='1ae5162fb16172cabbc39d19071ad5d2832e5db07dcaa2ac5df2a8f7d657c043';
const ROCK_SKIN_ANCHORS=[[-1368,-864,138],[-1332,-180,168],[-1368,504,206],[1332,-792,141],[1332,-36,174],[1296,612,195]];
const rockSkinDigest=async raw=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',raw)),v=>v.toString(16).padStart(2,'0')).join('');
export async function prepareArrakisRockSkins(fs,fetcher=globalThis.fetch){
 const m=await fetcher(ROCK_SKIN_ROOT+'manifest.json').then(r=>{if(!r.ok)throw Error('Нет проверенных моделей скал');return r.json();});
 if(m?.version!==1||m.prototype!==false||!Array.isArray(m.entries)||m.entries.length!==6||new Set(m.entries.map(e=>e.sha256)).size!==6)throw Error('Некорректный комплект скал');
 const dir='/rodir/valve/models/hive';fs.mkdirTree(dir);
 const entries=await Promise.all(m.entries.map(async(e,i)=>{const id='hive_arrakis_r7_rock_'+String(i).padStart(2,'0'),anchor=ROCK_SKIN_ANCHORS[i];
  if(e.region!==i||e.id!==id||e.file!==id+'.mdl'||e.slot!==32+i||e.bspSha256!==ROCK_SKIN_BSP||!Array.isArray(e.anchorNative)||e.anchorNative.length!==3||e.anchorNative.some((v,j)=>!Number.isFinite(v)||v!==anchor[j])||!Number.isInteger(e.bytes)||e.bytes<244||e.bytes>2097152||!Number.isInteger(e.vertices)||e.vertices<1000||e.vertices>3000||!Number.isInteger(e.triangles)||e.triangles<2000||e.triangles>5000||!/^[a-f0-9]{64}$/.test(e.sha256))throw Error('Модель скалы не соответствует месту установки');
  const raw=new Uint8Array(await fetcher(ROCK_SKIN_ROOT+e.file).then(r=>{if(!r.ok)throw Error('Нет ресурса скалы '+e.id);return r.arrayBuffer();})),d=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
  if(raw.length!==e.bytes||String.fromCharCode(...raw.slice(0,4))!=='IDST'||d.getInt32(4,true)!==10||d.getInt32(72,true)!==raw.length||await rockSkinDigest(raw)!==e.sha256)throw Error('Неверные байты модели скалы');
  if(d.getInt32(140,true)!==1||d.getInt32(164,true)!==1||d.getInt32(180,true)!==4||d.getInt32(204,true)<1||d.getInt32(204,true)>4)throw Error('Модель скалы не статическая');
  const bounds=[88,100].map(o=>[d.getFloat32(o,true),d.getFloat32(o+4,true),d.getFloat32(o+8,true)]);if(bounds.flat().some(v=>!Number.isFinite(v)||Math.abs(v)>260)||bounds[0].some((v,j)=>bounds[1][j]-v<=.001))throw Error('Неверные границы скалы');fs.writeFile(dir+'/'+e.file,raw);return e;
 }));return entries;
}
export function createArrakisRockSkins(entries,body){
 const ids=new Map(entries.map(e=>[e.file,e])),loaded=new Set;let frames=0;body.dataset.arrakisRockSkin='pending';body.dataset.arrakisRockSkinLoaded='0';body.dataset.arrakisRockSkinFrames='0';body.dataset.arrakisRockSkinCommands='0';
 return{draw(command){for(const e of entries)command('hive_actor '+[e.slot,e.id,...e.anchorNative.map(v=>v.toFixed(3)),0,0].join(' '));frames++;body.dataset.arrakisRockSkinFrames=String(frames);body.dataset.arrakisRockSkinCommands=String(frames*entries.length);},observe(line){const m=/(?:^|\s)HIVE_ACTOR_LOADED models\/hive\/(hive_arrakis_r7_rock_[0-9]{2}\.mdl)(?:\s|$)/.exec(line);if(!m||!ids.has(m[1]))return false;loaded.add(m[1]);body.dataset.arrakisRockSkinLoaded=String(loaded.size);if(loaded.size===entries.length)body.dataset.arrakisRockSkin='loaded';return true;}};
}
