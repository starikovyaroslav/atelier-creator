// R13 physically matched Blender rear escarpment. Eight fixed native draw
// slots avoid visible popping from the static-actor distance cutoff. No
// interaction, state, reward, audio, route or movement logic.
const ROOT='/xash/worlds/arrakis/basin/rear/';
const BSP='d9b7b769581ec0e0946cbd37a5c141f5fe61074606277d03d6b36d4625eda33a';
const SITES=[["hive_arrakis_r13_rear_geology_00",8,[-1417.5,-1588.0,95.0],1256,920,320464,"304721f7802f5cc1b2d74eebc7122ae3c4345613f5537cf1882520af7b20922a"],["hive_arrakis_r13_rear_geology_01",9,[-1012.5,-1588.0,95.0],1308,855,320128,"9733dafb88addb38d52aa989bdbd06a91c026895263d8f4d3974573971c35430"],["hive_arrakis_r13_rear_geology_02",10,[-607.5,-1588.0,95.0],1244,787,316696,"307b667e68c0f39dd0b2efa965b614fcf63230cd0b3b58ef77074f0211d05310"],["hive_arrakis_r13_rear_geology_03",11,[-202.5,-1588.0,95.0],1184,762,314488,"37363cf2be376c7c7ef54d939fcb2706d77980edaae02641d636499316394b10"],["hive_arrakis_r13_rear_geology_04",12,[202.5,-1588.0,95.0],1020,668,307776,"32e6004af2fe9a339f8f0b560492742648cda243ea55fe0a0f7539aac981df50"],["hive_arrakis_r13_rear_geology_05",13,[607.5,-1588.0,95.0],1124,716,311728,"232326c08f8fbf4504e9f8aca869db705f511fb587e1e3ee49406af0daf693b6"],["hive_arrakis_r13_rear_geology_06",14,[1012.5,-1588.0,95.0],1304,821,319144,"40d7472a6e6b53ce92c878003a7d10b06de6b21a39a58b579dc79489cbb6abaa"],["hive_arrakis_r13_rear_geology_07",15,[1417.5,-1588.0,95.0],1478,1063,329956,"bf608fbb42a774e9f99d82acd3af429bd908c5c94f1e9fbc739d471b48b20e17"]];
const hash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const eq=(a,b)=>Array.isArray(a)&&a.length===b.length&&a.every((v,i)=>v===b[i]);
export async function prepareArrakisRear(fs,fetcher=globalThis.fetch){
 const m=await fetcher(ROOT+'manifest.json').then(r=>{if(!r.ok)throw Error('Нет модели задней гряды');return r.json();});
 if(m.version!==1||m.prototype!==false||!Array.isArray(m.entries)||m.entries.length!==8)throw Error('Некорректные модели гряды');
 const dir='/rodir/valve/models/hive';fs.mkdirTree(dir);
 const checked=await Promise.all(m.entries.map(async(e,i)=>{
  const [id,slot,anchor,tri,verts,bytes,sha]=SITES[i];
  if(e.id!==id||e.file!==id+'.mdl'||e.slot!==slot||!eq(e.anchorNative,anchor)||e.bspSha256!==BSP||e.bytes!==bytes||e.triangles!==tri||e.uniqueNativeVertices!==verts||e.sha256!==sha)throw Error('Несоответствие модели гряды');
  const raw=new Uint8Array(await fetcher(ROOT+e.file).then(r=>{if(!r.ok)throw Error('Нет ресурса гряды');return r.arrayBuffer();})),d=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
  if(raw.length!==bytes||String.fromCharCode(...raw.slice(0,4))!=='IDST'||d.getInt32(4,true)!==10||d.getInt32(72,true)!==bytes||await hash(raw)!==sha||d.getInt32(140,true)!==1||d.getInt32(164,true)!==1||d.getInt32(180,true)!==1||d.getInt32(204,true)<1||d.getInt32(204,true)>4)throw Error('Неверные байты модели гряды');
  const bounds=[88,100].map(o=>[d.getFloat32(o,true),d.getFloat32(o+4,true),d.getFloat32(o+8,true)]);
  if(bounds.flat().some(v=>!Number.isFinite(v)||Math.abs(v)>270)||bounds[0].some((v,j)=>bounds[1][j]-v<=.001))throw Error('Неверные границы гряды');
  return {e,raw};
 }));
 for(const {e,raw} of checked) fs.writeFile(dir+'/'+e.file,raw);return checked.map(r=>r.e);
}
export function createArrakisRear(entries,body){
 const expected=new Set(entries.map(e=>e.file)),loaded=new Set;let frames=0;
 Object.assign(body.dataset,{arrakisRear:'pending',arrakisRearLoaded:'0',arrakisRearFrames:'0',arrakisRearCommands:'0'});
 return{draw(command){for(const e of entries)command('hive_actor '+[e.slot,e.id,...e.anchorNative.map(v=>v.toFixed(3)),0,0].join(' '));frames++;body.dataset.arrakisRearFrames=String(frames);body.dataset.arrakisRearCommands=String(frames*entries.length);},observe(line){const m=/(?:^|\s)HIVE_ACTOR_LOADED models\/hive\/(hive_arrakis_r13_rear_geology_[0-9]{2}\.mdl)(?:\s|$)/.exec(line);if(!m||!expected.has(m[1]))return false;loaded.add(m[1]);body.dataset.arrakisRearLoaded=String(loaded.size);if(loaded.size===8)body.dataset.arrakisRear='loaded';return true;}};
}
