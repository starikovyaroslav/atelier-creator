// Fixed private tribunal art only; existing native BSP, cast and gameplay own collision/state.
export async function prepareTribunal39(fs,fetcher=fetch){
 const root='/xash/worlds/hive/verdict/tribunal/',dir='/rodir/valve/models/hive/';
 const modes=['pending','order','compromise','residents'],ids=['r39_nave','r39_west','r39_east','r39_rear',...modes.map(m=>'r39_seal_'+m),'r39_inlay'];
 const digest=async a=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',a)),x=>x.toString(16).padStart(2,'0')).join('');
 async function read(p){const r=await fetcher(root+p);if(!r.ok)throw Error('Не удалось загрузить оформление совета');return new Uint8Array(await r.arrayBuffer());}
 const raw=await read('manifest.json');
 if(await digest(raw)!=='5f1d63f97dc4d8c389f51dbc60ba9d27cd6e4e6d0c3431838ffcb43d0b459b6b')throw Error('Повреждён комплект совета');
 const m=JSON.parse(new TextDecoder().decode(raw));
 if(m.version!==1||m.zone!=='verdict'||m.bspSha256!=='f0ec0c147ec634c6695890017254921007eb71d129897dfd21b175321740ab12'||m.models?.length!==ids.length||m.placements?.length!==14||m.lights?.length!==4)throw Error('Неверный комплект совета');
 const chosen=new Map(modes.map(mode=>[mode,m.placements.filter(e=>e.outcome===null||e.outcome===mode)]));
 for(const [mode,entries] of chosen)if(entries.length!==11||entries.some((e,i)=>e.slot!==i+16||!ids.includes(e.id)||!Array.isArray(e.anchorNative)||e.anchorNative.length!==3||!e.anchorNative.every(Number.isFinite)||(e.slot===25?e.id!=='r39_seal_'+mode:e.outcome!==null)))throw Error('Неверная расстановка совета');
 for(const lamp of m.lights)if(!Array.isArray(lamp)||lamp.length!==7||!lamp.every(Number.isFinite)||lamp.slice(3).some(x=>x<0||x>255))throw Error('Неверный свет совета');
 const verified=await Promise.all(m.models.map(async(e,i)=>{
  if(e.id!==ids[i]||e.file!==e.id+'.mdl'||!Number.isInteger(e.bytes)||e.bytes<=244||e.bytes>=2097152||!Number.isInteger(e.parts)||e.parts<1||e.parts>12||!Number.isInteger(e.textures)||e.textures<1||e.textures>16||!Number.isInteger(e.uniqueNativeVertices)||e.uniqueNativeVertices<1||e.uniqueNativeVertices>16384||!Number.isInteger(e.triangles)||e.triangles<1||e.triangles>4000)throw Error('Неверная модель совета');
  const bytes=await read(e.file);const d=new DataView(bytes.buffer);
  if(bytes.length!==e.bytes||await digest(bytes)!==e.sha256||d.getInt32(0,true)!==0x54534449||d.getInt32(4,true)!==10||d.getInt32(72,true)!==e.bytes||d.getInt32(180,true)!==e.textures||d.getInt32(204,true)!==e.parts)throw Error('Повреждена модель совета');
  return {e,bytes};
 }));
 for(const {e,bytes} of verified)fs.writeFile(dir+e.file,bytes);
 const commands=new Map([...chosen].map(([mode,entries])=>[mode,entries.map(e=>'hive_actor '+[e.slot,e.id,...e.anchorNative.map(x=>x.toFixed(3)),0,0].join(' '))]));
 return {
  draw(command,verdict){const mode=verdict==null?'pending':verdict;if(!commands.has(mode))throw Error('Неверное решение совета');for(const c of commands.get(mode))command(c);},
  light(command){m.lights.forEach(([x,y,z,...rgb],i)=>command('hive_chapter_light '+[i+4,(x*36).toFixed(2),(-z*36).toFixed(2),(y*36).toFixed(2),...rgb].join(' ')));}
 };
}
