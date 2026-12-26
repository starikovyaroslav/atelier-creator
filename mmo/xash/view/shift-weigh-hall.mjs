// Weigh Hall. Stockroom decoration leases 37, 41, 42, 45, 46 in the complete Shift package.
import {CHAPTER_LIGHTS} from './hive-chapter-lights.mjs';
const ROOT='/xash/shift/weigh-kit/';
const BSP='b89c3124350efe279c63143b54b7786784a23f8ac661e0f2abe8e6534000d121';
const SITES=[["hive_weigh_counter",37,[-181.446,573.593,69.326],2080,3936,457840,"e7356120b4e7500c66f4b264c9bfc8049c26bd4fa327d151b6349c88b7bdf583",6,3,[[-90.72587585449219,-20.18552589416504,-61.10179901123047],[90.72599792480469,20.1854190826416,61.10199737548828]]],["hive_weigh_west",41,[56.592,613.697,290.556],5672,10536,855768,"d9d706f306783467c9458ad80b169c917fdfb7f776e20ff0bb6758ae3dc26da8",7,8,[[-499.26678466796875,-205.12362670898438,-285.0840148925781],[499.2665100097656,205.12295532226562,285.083984375]]],["hive_weigh_east",42,[276.142,616.166,290.556],5672,10536,855768,"e6e00c18ca3c0175da9c5e76af41f9c0a4ac0455da19c0048abb941f3ebc8d2e",7,8,[[-279.7160339355469,-202.6541290283203,-285.0840148925781],[279.7165222167969,202.65396118164062,285.083984375]]],["hive_weigh_rose",45,[215.622,712.683,286.236],6784,13176,839268,"d70d628c4f90d06fe7487f8d276996876775e6ce63a02ab66fd7c41dbce6763c",7,11,[[-371.5019836425781,-295.4070129394531,-280.7640075683594],[371.50201416015625,295.4070129394531,280.7640075683594]]],["hive_weigh_piers",46,[7.452,864.18,250.29],5576,10176,777712,"cefcc8a700ed3a718bd5b50d39dc92f9386b24fd7a86d113f4443fdc2ef064e4",6,9,[[-579.6719970703125,-144.5040283203125,-250.11000061035156],[579.6719970703125,144.50396728515625,250.1099853515625]]]];
const hash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
const eq=(a,b)=>Array.isArray(a)&&a.length===b.length&&a.every((v,i)=>v===b[i]);
export async function loadWeighHall(fs,fetcher=globalThis.fetch){
 const m=await fetcher(ROOT+'manifest.json').then(r=>{if(!r.ok)throw Error('Нет набора зала распределения');return r.json();});
 if(m.version!==1||m.prototype!==false||!Array.isArray(m.entries)||m.entries.length!==SITES.length)throw Error('Некорректный набор зала распределения');
 const checked=await Promise.all(m.entries.map(async(e,i)=>{
  const [id,slot,anchor,tri,verts,bytes,sha,textures,parts,exactBounds]=SITES[i];
  if(e.id!==id||e.file!==id+'.mdl'||e.slot!==slot||!eq(e.anchorNative,anchor)||e.bspSha256!==BSP||e.bytes!==bytes||e.triangles!==tri||e.uniqueNativeVertices!==verts||e.sha256!==sha||e.textures!==textures||e.parts!==parts||!Array.isArray(e.bounds)||e.bounds.length!==2||e.bounds.some((v,j)=>!eq(v,exactBounds[j])))throw Error('Несоответствие архитектуры зала распределения');
  const raw=new Uint8Array(await fetcher(ROOT+e.file).then(r=>{if(!r.ok)throw Error('Нет модели зала распределения');return r.arrayBuffer();})),d=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
  if(raw.length!==bytes||String.fromCharCode(...raw.slice(0,4))!=='IDST'||d.getInt32(4,true)!==10||d.getInt32(72,true)!==bytes||await hash(raw)!==sha||d.getInt32(140,true)!==1||d.getInt32(164,true)!==1||d.getInt32(180,true)!==textures||d.getInt32(204,true)!==parts||parts<1||parts>12)throw Error('Неверные байты модели зала');
  const bounds=[88,100].map(o=>[d.getFloat32(o,true),d.getFloat32(o+4,true),d.getFloat32(o+8,true)]);
  if(bounds.some((v,i)=>!eq(v,exactBounds[i]))||bounds[0].some((v,j)=>bounds[1][j]-v<=.001))throw Error('Неверные границы архитектуры');
  return {e,raw};
 }));
 fs.mkdirTree('/rodir/valve/models/hive');for(const {e,raw} of checked)fs.writeFile('/rodir/valve/models/hive/'+e.file,raw);
 return checked.map(x=>x.e);
}
export function activateWeighHall(engine,entries){
 if(!entries||entries.length!==SITES.length)throw Error('Набор зала распределения не готов');
 for(const e of entries)engine.em.command('hive_static '+[e.slot,e.id,...e.anchorNative.map(v=>v.toFixed(3)),0,0].join(' '));
 document.body.dataset.weighHallCount=String(entries.length);
 document.body.dataset.weighHallLighting='original';
}

// Lamps at the desk and two cool return piers. Leave slots 3–7 to existing
// queue, threshold and machine-room logic. Restore the entry bay on return.
const practicals=[[-5.075,1.91,-15.08,246,159,78,122],[-4.19,2.64,-25.99,107,192,212,177],[4.19,2.64,-25.99,107,192,212,177]];
export function weighHallLight(engine,p,active){
 if(!p||![p.x,p.y,p.z].every(Number.isFinite))return active;
 const inside=p.z<(active?-7.1:-8.55)&&Math.abs(p.x)<18.2;
 if(inside!==active){
  document.body.dataset.weighHallLighting=inside?'hall':'original';
  const items=inside?practicals:CHAPTER_LIGHTS['shift-reconstruction'];
  for(let i=0;i<3;i++){
   const [x,y,z,r,g,b,rad]=items[i];
   engine.em.command('hive_chapter_light '+[i,(x*36).toFixed(2),(-z*36).toFixed(2),(y*36).toFixed(2),r,g,b,rad].join(' '));
  }
 }
 return inside;
}
