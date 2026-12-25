// R11 Blender-authored station collector architecture. Structural mounted
// models match exact checked rooftop native collision cores; no state or task.
const ROOT='/xash/worlds/arrakis/basin/compound/';
const BSP='38f39adfe882b2716d2d920d6eccc4b4cbebee42138ac8ced66e271cd63553fb';
const SITES=[
 ['roof_main',[832,568,255],2424,3748,1213812],
 ['roof_secondary',[704,568,218],2224,2918,1187012],
 ['wall_west',[535,522,90],1606,3310,1181160],
 ['wall_east_entry',[738,522,90],1726,3724,1195040]
];
const hash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const eq=(a,b)=>Array.isArray(a)&&a.length===b.length&&a.every((v,i)=>v===b[i]);
export async function prepareArrakisCompound(fs,fetcher=globalThis.fetch){
 const m=await fetcher(ROOT+'manifest.json').then(r=>{if(!r.ok)throw Error('Missing condenser compound');return r.json();});
 if(m.version!==1||m.prototype!==false||!Array.isArray(m.entries)||m.entries.length!==4||new Set(m.entries.map(e=>e.sha256)).size!==4)throw Error('Invalid condenser compound');
 const dir='/rodir/valve/models/hive';fs.mkdirTree(dir);
 const records=await Promise.all(m.entries.map(async(e,i)=>{
  const [key,anchor,tri,verts,bytes]=SITES[i],id='hive_arrakis_r11_'+key;
  if(e.id!==id||e.file!==id+'.mdl'||e.slot!==38+i||!eq(e.anchorNative,anchor)||e.bspSha256!==BSP||e.bytes!==bytes||e.triangles!==tri||e.uniqueNativeVertices!==verts||!/^[a-f0-9]{64}$/.test(e.sha256))throw Error('Compound not matched to native roof');
  const raw=new Uint8Array(await fetcher(ROOT+e.file).then(r=>{if(!r.ok)throw Error('Missing compound asset');return r.arrayBuffer();})),d=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
  if(raw.length!==bytes||String.fromCharCode(...raw.slice(0,4))!=='IDST'||d.getInt32(4,true)!==10||d.getInt32(72,true)!==bytes||await hash(raw)!==e.sha256||d.getInt32(140,true)!==1||d.getInt32(164,true)!==1||d.getInt32(180,true)!==4||d.getInt32(204,true)!==3)throw Error('Invalid compound studio model');
  const bounds=[88,100].map(o=>[d.getFloat32(o,true),d.getFloat32(o+4,true),d.getFloat32(o+8,true)]);
  if(bounds.flat().some(v=>!Number.isFinite(v)||Math.abs(v)>270)||bounds[0].some((v,j)=>bounds[1][j]-v<=.001))throw Error('Invalid compound native bounds');
  return {e,raw};
 }));
 for(const {e,raw} of records)fs.writeFile(dir+'/'+e.file,raw);
 return records.map(r=>r.e);
}
export function createArrakisCompound(entries,body){
 const byFile=new Set(entries.map(e=>e.file)),loaded=new Set;let frames=0;
 Object.assign(body.dataset,{arrakisCompound:'pending',arrakisCompoundLoaded:'0',arrakisCompoundFrames:'0',arrakisCompoundCommands:'0'});
 return{
  draw(command){for(const e of entries)command('hive_actor '+[e.slot,e.id,...e.anchorNative.map(v=>v.toFixed(3)),0,0].join(' '));frames++;body.dataset.arrakisCompoundFrames=String(frames);body.dataset.arrakisCompoundCommands=String(frames*entries.length);},
  observe(line){const m=/(?:^|\s)HIVE_ACTOR_LOADED models\/hive\/(hive_arrakis_r11_[a-z_]+\.mdl)(?:\s|$)/.exec(line);if(!m||!byFile.has(m[1]))return false;loaded.add(m[1]);body.dataset.arrakisCompoundLoaded=String(loaded.size);if(loaded.size===4)body.dataset.arrakisCompound='loaded';return true;}
 };
}
